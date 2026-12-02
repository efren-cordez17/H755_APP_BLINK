/*
 * app_header.c
 *
 *  Created on: Dec 2, 2026
 *      Author: jefje
 */


#include "app_header.h"

__attribute__((section(".header"), used))

const app_header_t app_header =
{
	.ota_request_flag = OTA_REQUEST_NONE,
	.magic_number = APP_MAGIC_NUMBER,
	.size_bytes  = 0U,
	.crc32 = 0U,
	.version = 1U,
};
