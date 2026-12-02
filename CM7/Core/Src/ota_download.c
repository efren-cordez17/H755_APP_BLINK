/*
 * ota_download.c
 *
 *  Created on: Dec 2, 2026
 *      Author: jefje
 */


#include "app_header.h"
#include "crc32.h"
#include "flash_driver.h"
#include "flash_layout.h"
#include "ota_download.h"
#include "ota_update.h"
#include "util.h"

#define OTA_SERVER_PORT 5000U
#define NETWORK_TIMEOUT_MS 5000U
#define DOWNLOAD_CHUNK_SIZE_BYTES 256U
static const char FIRMWARE_REQUEST[] = "GET_FW";

static bool Is_Prefix_Acceptable(const ota_image_prefix_t *prefix)
{
	return prefix->magic_number == APP_MAGIC_NUMBER && prefix->payload_size_bytes != 0U && sizeof *prefix + prefix->payload_size_bytes <= OTA_STORAGE_SIZE_BYTES;
}

static ota_download_status_t Stage_Prefix(const ota_image_prefix_t *prefix)
{
	if(Erase_Flash(OTA_STORAGE_ADDRESS, OTA_STORAGE_SIZE_BYTES) != FLASH_STATUS_OK)
		return OTA_DOWNLOAD_STAGE_ERASE_FAILED;
	if(Write_Flash(OTA_STORAGE_ADDRESS, prefix, sizeof *prefix) != FLASH_STATUS_OK)
		return OTA_DOWNLOAD_STAGE_WRITE_FAILED;
	return OTA_DOWNLOAD_OK;
}

/* Check what really landed in flash before asking bootloader to install it */
static bool Is_Staged_Payload_Intact(const ota_image_prefix_t *prefix)
{
	const void *payload = (const void *)(OTA_STORAGE_ADDRESS + sizeof *prefix);
	return Update_Crc32(CRC32_INITIAL_VALUE, payload, prefix->payload_size_bytes) == prefix->payload_crc32;
}
