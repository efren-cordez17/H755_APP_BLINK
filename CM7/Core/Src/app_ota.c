/*
 * app_ota.c
 *
 *  Created on: 03-Jan-2026
 *      Author: arunrawat
 */


#include "flash_layout.h"
#include "main.h"
#include "app_ota.h"
#include "flash_operations.h"
#include "string.h"
#include "app_header.h"
#include "crc32.h"

extern UART_HandleTypeDef huart8;
extern UART_HandleTypeDef huart3;

#define OTA_FLAG_START		1

void enable_ota_request(void)
{
	uint32_t block[8];
	memset(block, 0xFF, sizeof(block));
	block[0] = OTA_FLAG_START;


    HAL_FLASH_Unlock();
    flash_erase_header();
    flash_write_flashword(APP_HEADER_ADDR, (const uint8_t *)OTA_FLAG_START);
    HAL_FLASH_Lock();

    NVIC_SystemReset();
}
