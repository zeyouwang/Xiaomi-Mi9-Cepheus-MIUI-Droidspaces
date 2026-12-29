/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef CEPHEUS_MODULE_VIEW_H
#define CEPHEUS_MODULE_VIEW_H

/* Byte positions for an immutable, read-only block device.
 * Use subtraction for range checks, including at the last sector. */
#define CEPHEUS_VIEW_BYTES (33820672U)
#define CEPHEUS_SECTOR_SIZE (512U)
#define CEPHEUS_PAGE_SIZE (4096U)

static inline int cepheus_view_range(unsigned long long sector, unsigned int len,
				 unsigned int offset, unsigned int *start)
{
	if (!start || !len || len > CEPHEUS_PAGE_SIZE ||
	    offset > CEPHEUS_PAGE_SIZE - len || len % CEPHEUS_SECTOR_SIZE ||
	    sector >= CEPHEUS_VIEW_BYTES / CEPHEUS_SECTOR_SIZE ||
	    len > CEPHEUS_VIEW_BYTES - sector * CEPHEUS_SECTOR_SIZE)
		return -1;
	*start = (unsigned int)(sector * CEPHEUS_SECTOR_SIZE);
	return 0;
}

static inline int cepheus_view_request(unsigned long long sector,
				   unsigned int length, int read_request)
{
	if (!read_request || !length || length % CEPHEUS_PAGE_SIZE ||
	    sector % (CEPHEUS_PAGE_SIZE / CEPHEUS_SECTOR_SIZE) ||
	    sector >= CEPHEUS_VIEW_BYTES / CEPHEUS_SECTOR_SIZE ||
	    length > CEPHEUS_VIEW_BYTES - sector * CEPHEUS_SECTOR_SIZE)
		return -1;
	return 0;
}
#endif
