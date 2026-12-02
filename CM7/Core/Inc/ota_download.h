/*
 * ota_download.h
 *
 *  Created on: Dec 2, 2026
 *      Author: jefje
 */

#ifndef INC_OTA_DOWNLOAD_H_
#define INC_OTA_DOWNLOAD_H_

#include <stdint.h>

typedef enum
{
	OTA_DOWNLOAD_OK = 0,
	OTA_DOWNLOAD_CONNECT_FAILED,
	OTA_DOWNLOAD_RECEIVE_FAILED,
	OTA_DOWNLOAD_BAD_PREFIX,
	OTA_DOWNLOAD_STAGE_ERASE_FAILED,
	OTA_DOWNLOAD_STAGE_WRITE_FAILED,
	OTA_DOWNLOAD_CRC_MISMATCH
}ota_download_status_t;

ota_download_status_t Download_Ota_Image(const uint8_t server_ip[4]);


#endif /* INC_OTA_DOWNLOAD_H_ */
