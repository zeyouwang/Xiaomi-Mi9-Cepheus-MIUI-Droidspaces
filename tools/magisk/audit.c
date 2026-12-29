/* Read-only host auditor. Links only boot.c and prints a digest. */
#define _GNU_SOURCE
#include "boot.h"
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#ifndef HOST_AUDIT
#error "Audit-only build"
#endif
static uint8_t *slurp(const char *name,size_t len) {
    struct stat st;
    int fd=open(name,O_RDONLY|O_NOFOLLOW);
    if(fd<0 || fstat(fd,&st) || !S_ISREG(st.st_mode) || st.st_size!=(off_t)len) exit(6);
    uint8_t *mem=malloc(len);
    if(!mem || read(fd,mem,len)!=(ssize_t)len || close(fd)) exit(7);
    return mem;
}
int main(int argc,char **argv) {
    if(argc!=3) return 8;
    uint8_t *old=slurp(argv[1],PART_BYTES),*k=slurp(argv[2],PAYLOAD_BYTES);
    uint8_t *out=malloc(PART_BYTES);
    if(!out) return 9;
    const char *err=mi9_compose(old,k,out);
    char hex[65];
    if(err){fprintf(stderr,"REFUSED: %s\n",err);return 2;}
    hash_hex(out,PART_BYTES,hex);
    puts(hex);
    free(old);free(k);free(out);
    return 0;
}
