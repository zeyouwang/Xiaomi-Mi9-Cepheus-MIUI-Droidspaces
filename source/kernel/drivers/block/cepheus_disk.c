// SPDX-License-Identifier: GPL-2.0-only
/* Mi 9 read-only filesystem source. Only Android init mounts the mapper.
 * The driver never loads modules. A missing or mismatched DT leaves it idle.
 */
#define pr_fmt(fmt) "cepheus-store: " fmt
#include <linux/bio.h>
#include <linux/blkdev.h>
#include <linux/bug.h>
#include <linux/crc32.h>
#include <linux/errno.h>
#include <linux/genhd.h>
#include <linux/highmem.h>
#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/vmalloc.h>
#include <linux/zlib.h>
#include "cepheus_early.h"
#include "cepheus_view.h"

extern const u8 cepheus_start[];
extern const u8 cepheus_end[];
static const u8 *cepheus_contents __ro_after_init;

static blk_qc_t cepheus_read(struct request_queue *q, struct bio *bio)
{
	struct bio_vec v;
	struct bvec_iter iter;
	unsigned int pos, copied = 0;
	void *p;

	if (!cepheus_contents || cepheus_view_request(bio->bi_iter.bi_sector,
			bio->bi_iter.bi_size, bio_op(bio) == REQ_OP_READ))
		goto refuse;

	bio_for_each_segment(v, bio, iter) {
		if (cepheus_view_range(iter.bi_sector, v.bv_len, v.bv_offset, &pos) ||
		    copied > bio->bi_iter.bi_size ||
		    v.bv_len > bio->bi_iter.bi_size - copied)
			goto refuse;
		p = kmap_atomic(v.bv_page);
		memcpy((u8 *)p + v.bv_offset, cepheus_contents + pos, v.bv_len);
		kunmap_atomic(p);
		flush_dcache_page(v.bv_page);
		copied += v.bv_len;
	}
	if (copied != bio->bi_iter.bi_size)
		goto refuse;
	pr_info_once("first read complete\n");
	bio_endio(bio);
	return BLK_QC_T_NONE;

refuse:
	pr_err_ratelimited("refused operation %u bytes %u\n",
			 (unsigned int)bio_op(bio), bio->bi_iter.bi_size);
	bio_io_error(bio);
	return BLK_QC_T_NONE;
}

static const struct block_device_operations cepheus_ops = {
	.owner = THIS_MODULE,
};

static int __init cepheus_disk_init(void)
{
	struct request_queue *queue;
	struct gendisk *disk;
	u8 *data;
	int major, result;

	BUILD_BUG_ON(PAGE_SIZE != CEPHEUS_PAGE_SIZE);
	BUILD_BUG_ON(CEPHEUS_VIEW_BYTES % CEPHEUS_PAGE_SIZE);
	BUILD_BUG_ON(CEPHEUS_VIEW_BYTES != CEPHEUS_PLAIN_BYTES);

	if (!cepheus_selected())
		return 0;

	if (cepheus_end - cepheus_start != CEPHEUS_DEFLATE_BYTES) {
		pr_err("compressed size mismatch\n");
		return -EINVAL;
	}
	data = vmalloc(CEPHEUS_VIEW_BYTES);
	if (!data)
		return -ENOMEM;
	result = zlib_inflate_blob(data, CEPHEUS_VIEW_BYTES, cepheus_start,
				   CEPHEUS_DEFLATE_BYTES);
	if (result != CEPHEUS_VIEW_BYTES ||
	    (crc32_le(~0U, data, CEPHEUS_VIEW_BYTES) ^ ~0U) != CEPHEUS_VIEW_CRC) {
		pr_err("payload failed to expand intact\n");
		result = -EIO;
		goto free_data;
	}
	major = register_blkdev(0, CEPHEUS_DISK);
	if (major <= 0) {
		result = major < 0 ? major : -EBUSY;
		goto free_data;
	}
	result = -ENOMEM;
	queue = blk_alloc_queue(GFP_KERNEL);
	if (!queue)
		goto free_major;
	blk_queue_make_request(queue, cepheus_read);
	blk_queue_logical_block_size(queue, CEPHEUS_PAGE_SIZE);
	blk_queue_physical_block_size(queue, CEPHEUS_PAGE_SIZE);
	queue_flag_set_unlocked(QUEUE_FLAG_NONROT, queue);
	disk = alloc_disk(1);
	if (!disk)
		goto free_queue;
	disk->major = major;
	disk->first_minor = 0;
	disk->fops = &cepheus_ops;
	disk->queue = queue;
	disk->flags |= GENHD_FL_NO_PART_SCAN;
	strlcpy(disk->disk_name, CEPHEUS_DISK, DISK_NAME_LEN);
	set_capacity(disk, CEPHEUS_VIEW_BYTES / CEPHEUS_SECTOR_SIZE);
	set_disk_ro(disk, 1);
	cepheus_contents = data;
	add_disk(disk);
	pr_info("module data ro=1 bytes=%u compressed=%u major=%d\n",
		CEPHEUS_VIEW_BYTES, CEPHEUS_DEFLATE_BYTES, major);
	return 0;

free_queue:
	blk_cleanup_queue(queue);
free_major:
	unregister_blkdev(major, CEPHEUS_DISK);
free_data:
	vfree(data);
	return result;
}
device_initcall(cepheus_disk_init);
