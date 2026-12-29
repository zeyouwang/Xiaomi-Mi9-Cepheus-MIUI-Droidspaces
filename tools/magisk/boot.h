#pragma once
#include <stddef.h>
#include <stdint.h>
#define PART_BYTES (128u*1024*1024)
#define PAYLOAD_BYTES 46120524u
#define PAYLOAD_HASH "ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8"
void hash_hex(const uint8_t *p,size_t n,char out[65]);
const char *mi9_compose(const uint8_t *src,const uint8_t *payload,uint8_t *output);
