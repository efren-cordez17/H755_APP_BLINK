/*
 * app_ota_request.c
 *
 *  Created on: Dec 2, 2026
 *      Author: jefje
 */


#include "main.h"
#include "app_header.h"
#include "app_ota_request.h"

void Request_Ota_Update_And_Reset(void)
{
	if (Set_Ota_Request(true) == FLASH_STATUS_OK)
		NVIC_SystemReset();						//Reset hands control to bootloader
}
