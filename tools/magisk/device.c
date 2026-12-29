/* Root-only device adapter for the explicitly activated Magisk module.
 * All paths are fixed. There are no slot, partition or payload CLI overrides.
 * Only the second confirmed action reaches the exclusive writable open.
 */
#define _GNU_SOURCE
#include "boot.h"
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <sys/statvfs.h>
#include <sys/statfs.h>
#include <sys/file.h>
#include <sys/sysmacros.h>
#include <sys/resource.h>
#include <sys/utsname.h>
#include <errno.h>
#include <fcntl.h>
#include <linux/fs.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#if !defined(__aarch64__) || !defined(__LP64__) || defined(HOST_AUDIT)
#error "The device adapter is only for the AArch64 package"
#endif
#define RAW "/dev/block/sde49"
#define BOOT "/dev/block/bootdevice/by-name/boot"
#define STORE "/data/adb/mi9-cepheus-rc1"
#define ACTIVE "/data/adb/modules/mi9_cepheus_rc1"
#define STAGED "/data/adb/modules_update/mi9_cepheus_rc1"
#define ORIGINAL "boot-before.img"
#define MARK "ready.sha256"
#define ARMFILE "confirm.once"
#define STARTED "write.started"
#define FINISHED "write.verified"
#define UNIT (1024u*1024)
#define SECTOR 4096u
#define REQUIRE(test,why) do {if(!(test)) fail(why);} while(0)

static void fail(const char *msg) {
    fprintf(stderr,"! REFUSED: %s\n",msg);
    exit(1);
}
static void *block_memory(size_t n) {
    void *p=NULL;
    REQUIRE(!posix_memalign(&p,SECTOR,n),"Not enough memory");
    memset(p,0,n);
    return p;
}
static bool transfer(int fd,uint8_t *p,size_t n,off_t off,bool writing) {
    while(n){
        size_t take=n>UNIT?UNIT:n;
        ssize_t got=writing?pwrite(fd,p,take,off):pread(fd,p,take,off);
        if(got<0 && errno==EINTR)continue;
        if(got<=0 || (size_t)got>take)return false;
        p+=got; n-=(size_t)got; off+=got;
    }
    return true;
}
static bool same(int fd,const uint8_t *p,uint8_t *tmp) {
    for(size_t at=0;at<PART_BYTES;at+=UNIT) {
        if(!transfer(fd,tmp,UNIT,(off_t)at,false) || memcmp(tmp,p+at,UNIT)) return false;
    }
    return true;
}
static bool own_regular(int fd,size_t bytes,bool private) {
    struct stat st;
    if(fstat(fd,&st) || !S_ISREG(st.st_mode) || st.st_uid || st.st_nlink!=1 ||
       st.st_size!=(off_t)bytes || (st.st_mode&0022))return false;
    return !private || !(st.st_mode&0077);
}
static int private_store(void) {
    struct stat st;
    struct statfs fs;
    struct statvfs cap;
    REQUIRE(!lstat("/data/adb",&st) && S_ISDIR(st.st_mode) && !st.st_uid &&
            !(st.st_mode&0022),"Unexpected /data/adb");
    REQUIRE(!mkdir(STORE,0700) || errno==EEXIST,"Cannot create private backup directory");
    int d=open(STORE,O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);
    REQUIRE(d>=0 && !fstat(d,&st) && !st.st_uid && (st.st_mode&0777)==0700 &&
            !fstatfs(d,&fs) && ((uint32_t)fs.f_type==0xef53u || (uint32_t)fs.f_type==0xf2f52010u) &&
            !fstatvfs(d,&cap) && cap.f_frsize && (uint64_t)cap.f_bavail*cap.f_frsize>=512ull*UNIT,
            "Need a private ext4/f2fs store and at least 512 MiB free");
    REQUIRE(!flock(d,LOCK_EX|LOCK_NB),"Another installer instance is running");
    return d;
}
static bool present(int dir,const char *path) {
    struct stat st;
    if(!fstatat(dir,path,&st,AT_SYMLINK_NOFOLLOW))return true;
    REQUIRE(errno==ENOENT,"Cannot inspect transaction state");
    return false;
}
static void save_new(int dir,const char *path,const void *data,size_t n) {
    int fd=openat(dir,path,O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC,0600);
    REQUIRE(fd>=0,"Refusing to replace a private file");
    bool ok=transfer(fd,(uint8_t*)data,n,0,true) && !fsync(fd);
    int rc=close(fd);
    REQUIRE(ok && !rc && !fsync(dir),"Cannot durably save private file");
}
static void load_exact(int dir,const char *path,void *data,size_t n) {
    int fd=openat(dir,path,O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC);
    REQUIRE(fd>=0 && own_regular(fd,n,true) && transfer(fd,data,n,0,false) && !close(fd),
            "Invalid private installer state");
}
static bool path_text(const char *path,char *out,size_t cap) {
    int fd=open(path,O_RDONLY|O_CLOEXEC);
    if(fd<0)return false;
    ssize_t n=read(fd,out,cap-1);
    close(fd);
    if(n<=0 || (size_t)n>=cap-1)return false;
    out[n]=0;
    return true;
}
static void environment(void) {
    struct utsname u;
    char power[32],*end=NULL;
    REQUIRE(!getuid() && !geteuid() && !uname(&u) && !strcmp(u.machine,"aarch64"),"Root and arm64 required");
    REQUIRE(path_text("/sys/class/power_supply/battery/capacity",power,sizeof(power)),"Cannot check battery");
    long level=strtol(power,&end,10);
    REQUIRE(level>=50 && level<=100 && end!=power && (!*end || !strcmp(end,"\n")),
            "Charge battery to 50% or more");
}
static int device(bool writable,dev_t *identity) {
    char *resolved=realpath(BOOT,NULL);
    REQUIRE(resolved && !strcmp(resolved,RAW),"Wrong boot alias");
    free(resolved);
    struct stat st;
    REQUIRE(!lstat(RAW,&st) && S_ISBLK(st.st_mode) && !st.st_uid,"Expected boot block device");
    dev_t disk=st.st_rdev;
    if(*identity)REQUIRE(*identity==disk,"Boot mapping changed");
    *identity=disk;
    char path[96],ue[2048];
    snprintf(path,sizeof(path),"/sys/dev/block/%u:%u/uevent",major(disk),minor(disk));
    REQUIRE(path_text(path,ue,sizeof(ue)) && strstr(ue,"\nPARTNAME=boot\n") &&
            strstr(ue,"\nDEVTYPE=partition\n"),"Expected the boot partition");
    int flags=writable?(O_RDWR|O_EXCL|O_DIRECT|O_SYNC):O_RDONLY;
    int fd=open(RAW,flags|O_CLOEXEC|O_NOFOLLOW);
    uint64_t n=0; int ro=-1;
    REQUIRE(fd>=0 && !fstat(fd,&st) && S_ISBLK(st.st_mode) && st.st_rdev==disk &&
            !ioctl(fd,BLKGETSIZE64,&n) && n==PART_BYTES,"Expected a 128 MiB boot partition");
    if(writable)REQUIRE(!ioctl(fd,BLKROGET,&ro) && !ro,"Boot device is read-only");
    return fd;
}
static void backup(int d,bool stage,const uint8_t *src,uint8_t *tmp,const char *receipt) {
    size_t len=strlen(receipt);
    if(stage && !present(d,ORIGINAL)) {
        REQUIRE(!present(d,MARK),"Original backup missing");
        save_new(d,ORIGINAL,src,PART_BYTES);
    }
    int fd=openat(d,ORIGINAL,O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC);
    REQUIRE(fd>=0 && own_regular(fd,PART_BYTES,true) && same(fd,src,tmp) && !close(fd),
            "Backup missing, changed, or for a different boot. It was not replaced");
    if(stage && !present(d,MARK))save_new(d,MARK,receipt,len);
    char check[256]={0};
    REQUIRE(len<sizeof(check),"Invalid receipt");
    load_exact(d,MARK,check,len);
    REQUIRE(!memcmp(check,receipt,len),"Different original or candidate");
    puts("Backup verified: " STORE "/" ORIGINAL);
}
/* Separate user actions on the same boot, 3 to 90 seconds apart. No automatic write. */
struct notice {char bootid[48]; int64_t when;};
static bool confirmed(int dir) {
    struct timespec t;
    struct notice now={0},last={0};
    REQUIRE(!clock_gettime(CLOCK_BOOTTIME,&t) &&
      path_text("/proc/sys/kernel/random/boot_id",now.bootid,sizeof(now.bootid)) &&
      strlen(now.bootid)==37,"Cannot identify this boot session");
    now.when=t.tv_sec;
    if(present(dir,ARMFILE)) {
        load_exact(dir,ARMFILE,&last,sizeof(last));
        bool session=!memcmp(now.bootid,last.bootid,sizeof(now.bootid)) &&
            last.when>0 && last.when<=now.when;
        if(session && now.when-last.when<3) {
            puts("未写入。请间隔至少 3 秒，确认已另存原始备份再点操作。");return false;
        }
        REQUIRE(!unlinkat(dir,ARMFILE,0) && !fsync(dir),"Cannot consume confirmation");
        if(session && now.when-last.when<=90)return true;
    }
    save_new(dir,ARMFILE,&now,sizeof(now));
    puts("尚未刷写。再次操作将直接修改 boot 分区，存在无法开机风险。");
    puts("请确认已把原始备份保存在手机之外，且能用 USB Fastboot 恢复。");
    puts("确认刷入时请返回模块页，3 到 90 秒内再点一次操作。超时自动取消。");
    return false;
}
/* Only sectors that differ between the two complete images can change.
   Write the header last. A power failure still requires external recovery. */
static bool replace_image(int fd,const uint8_t *from,uint8_t *to,uint8_t *tmp) {
    for(size_t at=SECTOR;at<PART_BYTES;) {
        size_t len=(PART_BYTES-at<UNIT)?PART_BYTES-at:UNIT;
        if(memcmp(from+at,to+at,len) && !transfer(fd,to+at,len,(off_t)at,true))return false;
        at+=len;
    }
    return !fsync(fd) && transfer(fd,to,SECTOR,0,true) && !fsync(fd) && same(fd,to,tmp);
}
int main(int argc,char **argv) {
    setvbuf(stdout,NULL,_IONBF,0);
    umask(0077);
    struct rlimit zero={0,0}; setrlimit(RLIMIT_CORE,&zero);
    REQUIRE(argc==2 && (!strcmp(argv[1],"prepare") || !strcmp(argv[1],"action")),
            "Use the Magisk app");
    bool stage=!strcmp(argv[1],"prepare");
    environment();
    int d=private_store();
    REQUIRE(!present(d,STARTED) && !present(d,FINISHED),"One-shot state already used. Inspect previous result");
    dev_t identity=0;
    int fd=device(false,&identity);
    int k=open(stage?STAGED "/Image-dtb":ACTIVE "/Image-dtb",O_RDONLY|O_NOFOLLOW|O_CLOEXEC);
    REQUIRE(k>=0 && own_regular(k,PAYLOAD_BYTES,false),"Wrong kernel payload file");
    uint8_t *src=block_memory(PART_BYTES),*out=block_memory(PART_BYTES);
    uint8_t *payload=block_memory(PAYLOAD_BYTES),*tmp=block_memory(UNIT);
    REQUIRE(transfer(k,payload,PAYLOAD_BYTES,0,false) && !close(k),"Kernel read error");
    REQUIRE(transfer(fd,src,PART_BYTES,0,false) && !close(fd),"Boot read error");
    const char *err=mi9_compose(src,payload,out);
    REQUIRE(!err,err);
    free(payload);
    char before[65],after[65],receipt[256];
    hash_hex(src,PART_BYTES,before);hash_hex(out,PART_BYTES,after);
    snprintf(receipt,sizeof(receipt),"%s  boot-before.img\n%s  candidate.img\n",before,after);
    backup(d,stage,src,tmp,receipt);
    if(stage) {
        puts("Preflight passed. No boot write. Export the private backup before using Action.");
        return 0;
    }
    if(!confirmed(d))return 0;
    environment();
    fd=device(true,&identity);
    REQUIRE(same(fd,src,tmp),"Boot changed during verification");
    /* The marker is durable before the first device write. Never auto-retry. */
    signal(SIGPIPE,SIG_IGN);signal(SIGTERM,SIG_IGN);signal(SIGINT,SIG_IGN);signal(SIGHUP,SIG_IGN);
    save_new(d,STARTED,receipt,strlen(receipt));
    puts("正在写入并核验 boot。不要重启或断电。");
    if(!replace_image(fd,src,out,tmp)){
        if(replace_image(fd,out,src,tmp)){
            puts("写入失败。已恢复原 boot 并读回确认。请停止操作。");
            return 4;
        }
        puts("危险：恢复未验证。不要普通重启，请使用电脑和外部备份进行恢复。");
        return 5;
    }
    if(close(fd)) {
        puts("读回一致但关闭异常。请保留开机状态，先核查备份。");return 6;
    }
    puts("boot 写入和读回一致，尚未重启。请保留原始备份。");
    save_new(d,FINISHED,receipt,strlen(receipt));
    close(d);
    return 0;
}
