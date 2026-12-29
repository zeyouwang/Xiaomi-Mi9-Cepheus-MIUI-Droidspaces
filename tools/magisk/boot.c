/* Xiaomi cepheus RC1. In-memory Android boot v1 transformation.
 * The parser has no device I/O. Reference values identify the public firmware,
 * the Magisk init executable and the public RC1 kernel, never a user's ramdisk.
 */
#include "boot.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>
#ifdef HOST_AUDIT
#include <openssl/sha.h>
typedef SHA_CTX SHA1_CTX;
typedef SHA256_CTX SHA2_CTX;
#define SHA1Init SHA1_Init
#define SHA1Update SHA1_Update
#define SHA1Final SHA1_Final
#define SHA256Init SHA256_Init
#define SHA256Update SHA256_Update
#define SHA256Final SHA256_Final
#else
#include <sha1.h>
#include <sha2.h>
#endif

#define PAGE 4096u
#define OLD 43981273u
#define OS_VERSION 369099098u
#define AVB_N 896u
#define CMD "fdd2a14ee73565864c22ba424e68943b0ee0cf48b1cfff73067b9f510b31e33a"
#define ORIGINAL "e806ed641f57df78c23fb6ee011df929098e92fa01b9208d6418dfd7bf3e7761"
#define STOCK_META "b869f7858f769c113ad374fa56c0e67f161f13f83d166719c4ed41322dfecbee"
#define INIT31 "c0c7cc1c8e1afb92bff602164f6aa1bb4103f5028d076216d8bef48496e2f4dc"
#define PATCHED "26821ce18dc9d886d8ed7df5285a653119cf147ae29cdbff07e8b9772ec2fdc6"
#define NEED(cond,why) do {if (!(cond)) return (why);} while(0)

static uint32_t le32(const uint8_t *p) {
    return (uint32_t)p[0] | (uint32_t)p[1]<<8 | (uint32_t)p[2]<<16 | (uint32_t)p[3]<<24;
}
static void put_le32(uint8_t *p,uint32_t v) {
    for(int i=0;i<4;i++) p[i]=(uint8_t)(v>>(8*i));
}
static uint64_t be64(const uint8_t *p) {
    uint64_t n=0;
    for(int i=0;i<8;i++) n=(n<<8)|p[i];
    return n;
}
static void put_be64(uint8_t *p,uint64_t v) {
    for(int i=0;i<8;i++) p[7-i]=(uint8_t)(v>>(8*i));
}
static bool zero(const uint8_t *p,size_t n) {
    for(size_t i=0;i<n;i++) if(p[i]) return false;
    return true;
}
static size_t page(size_t n) {return (n+PAGE-1)&~(size_t)(PAGE-1);}
void hash_hex(const uint8_t *p,size_t n,char out[65]) {
    SHA2_CTX h;
    uint8_t x[32];
    const char *hex="0123456789abcdef";
    SHA256Init(&h); SHA256Update(&h,p,n); SHA256Final(x,&h);
    for(int i=0;i<32;i++){out[2*i]=hex[x[i]>>4]; out[2*i+1]=hex[x[i]&15];}
    out[64]=0;
}
static bool matches(const uint8_t *p,size_t n,const char *ref) {
    char hex[65]; hash_hex(p,n,hex); return strcmp(hex,ref)==0;
}
static void legacy_id(const uint8_t *kernel,size_t n,const uint8_t *ram,size_t r,uint8_t out[32]) {
    SHA1_CTX h;
    uint8_t w[4],empty[8]={0};
    memset(out,0,32);
    SHA1Init(&h);
    SHA1Update(&h,kernel,n);put_le32(w,(uint32_t)n);SHA1Update(&h,w,4);
    SHA1Update(&h,ram,r);put_le32(w,(uint32_t)r);SHA1Update(&h,w,4);
    SHA1Update(&h,empty,sizeof(empty)); SHA1Final(out,&h);
}
static bool num(const uint8_t *p,uint32_t *result) {
    uint32_t x=0;
    for(int i=0;i<8;i++) {
        unsigned c=p[i];
        if(c>='0' && c<='9') c-='0';
        else if(c>='a' && c<='f') c=c-'a'+10u;
        else if(c>='A' && c<='F') c=c-'A'+10u;
        else return false;
        x=(x<<4)|c;
    }
    *result=x;
    return true;
}
/* Read only names, lengths and init identity. Never extract private entries. */
static bool valid_cpio(const uint8_t *p,size_t n) {
    bool init=false,magisk=false;
    for(size_t i=0,items=0;i+110<=n && items<4096;items++){
        uint32_t sz,ln,mode;
        if(memcmp(p+i,"070701",6) || !num(p+i+54,&sz) || !num(p+i+94,&ln) ||
           !num(p+i+14,&mode) || ln<2 || ln>4096) return false;
        i+=110;
        if(ln>n-i || p[i+ln-1] || memchr(p+i,0,ln-1)) return false;
        const char *name=(const char*)p+i;
        i=(i+ln+3)&~(size_t)3;
        if(i>n || sz>n-i) return false;
        if(!strcmp(name,"TRAILER!!!"))
            return !sz && init && magisk && zero(p+i,n-i);
        if(!strcmp(name,"init")){
            if(init || (mode&0170000u)!=0100000u || !(mode&0111u) ||
               sz!=184376u || !matches(p+i,sz,INIT31)) return false;
            init=true;
        } else if(!strcmp(name,".backup/.magisk")){
            if(magisk || sz==0 || (mode&0170000u)!=0100000u) return false;
            magisk=true;
        }
        i=(i+sz+3)&~(size_t)3;
    }
    return false;
}

/* Input size is fixed by the caller. src and output must not overlap. */
const char *mi9_compose(const uint8_t *src,const uint8_t *payload,uint8_t *output) {
    NEED(!memcmp(src,"ANDROID!",8) && le32(src+12)==32768 && zero(src+20,12) &&
         le32(src+32)==256 && le32(src+36)==PAGE && le32(src+40)==1 &&
         le32(src+44)==OS_VERSION && zero(src+48,16) && zero(src+1632,12) &&
         le32(src+1644)==1648 && zero(src+1648,PAGE-1648),"Unsupported Android v1 header");
    NEED(matches(src+64,333,CMD) && zero(src+397,179) && zero(src+608,1024),
         "Unexpected MIUI boot command line");
    uint32_t r=le32(src+16);
    NEED(le32(src+8)==OLD,"Stock kernel with Magisk required; custom or already installed");
    NEED(r>0 && r<=16u*1024*1024,"Missing or unsupported Magisk ramdisk");
    const size_t orig_ram=PAGE+page(OLD),new_ram=PAGE+page(PAYLOAD_BYTES);
    const size_t orig_end=orig_ram+page(r),new_end=new_ram+page(r);
    NEED(orig_end+PAGE+64<PART_BYTES && new_end+PAGE+64<PART_BYTES,"Invalid image lengths");
    const uint8_t *ram=src+orig_ram,*meta=src+orig_end,*footer=src+PART_BYTES-64;
    NEED(zero(src+PAGE+OLD,orig_ram-PAGE-OLD) && zero(ram+r,page(r)-r) &&
         zero(meta+AVB_N,(size_t)(footer-meta)-AVB_N),"Unexpected data in image padding");
    NEED(!memcmp(footer,"AVBf\0\0\0\1\0\0\0\0",12) && be64(footer+12)==orig_end &&
         be64(footer+20)==orig_end && be64(footer+28)==AVB_N && zero(footer+36,28),
         "Unexpected AVB footer");
    /* Only the exact, unsigned, stock boot-local descriptor retained by Magisk.
       No keys, algorithm choices, flags or external vbmeta are changed. */
    NEED(matches(meta,AVB_N,STOCK_META) && !memcmp(meta,"AVB0",4) && zero(meta+28,4)
         && zero(meta+120,4) && !memcmp(meta+388,"boot",4),"Unsupported boot metadata");
    uint8_t id[32];
    legacy_id(src+PAGE,OLD,ram,r,id);
    NEED(!memcmp(id,src+576,32),"Boot header ID mismatch");
    NEED(!memcmp(src+PAGE+33830267,"want_initramfs",15),"Expected Magisk kernel marker");
    /* Use the output as scratch to normalize the stock kernel for matching. */
    memcpy(output,src+PAGE,OLD);
    memcpy(output+33830267,"skip",4);
    NEED(matches(output,OLD,ORIGINAL),"Wrong original kernel");
    NEED(valid_cpio(ram,r),"Expected intact Magisk 31.1 ramdisk");
    NEED(matches(payload,PAYLOAD_BYTES,PAYLOAD_HASH),"RC1 kernel payload damaged");
    memset(output,0,PART_BYTES);
    memcpy(output,src,PAGE);
    put_le32(output+8,PAYLOAD_BYTES);
    memcpy(output+PAGE,payload,PAYLOAD_BYTES);
    memcpy(output+PAGE+31737235,"want",4);
    NEED(matches(output+PAGE,PAYLOAD_BYTES,PATCHED),"RC1 initramfs marker mismatch");
    memcpy(output+new_ram,ram,r);
    legacy_id(output+PAGE,PAYLOAD_BYTES,ram,r,output+576);
    uint8_t *vb=output+new_end,*tail=output+PART_BYTES-64;
    memcpy(vb,meta,AVB_N);
    put_be64(vb+272,new_end);
    SHA2_CTX h;
    SHA256Init(&h); SHA256Update(&h,vb+392,32); SHA256Update(&h,output,new_end);
    SHA256Final(vb+424,&h);
    memcpy(tail,footer,64); put_be64(tail+12,new_end); put_be64(tail+20,new_end);
    NEED(!memcmp(output+new_ram,ram,r) && !memcmp(output+64,src+64,512) &&
         !memcmp(vb+456,meta+456,AVB_N-456),"Output round trip mismatch");
    return NULL;
}
