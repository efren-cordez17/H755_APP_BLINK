/*
 * app_ota.c
 *
 *  enable_ota_request() removed (it erased S1, which now holds the boot flag
 *  records). The app only checks bank 2 S7 and adds IMAGE_READY; it never erases S1.
 */

#include "main.h"
#include "app_ota.h"
#include "flash_layout.h"
#include "app_header.h"
#include "bl_image.h"            // image_check (shared with the bootloader)
#include "boot_flags.h"          // flags_append (shared with the bootloader)
#include "bl_errors.h"

int app_request_update(void)
{
    const ota_image_hdr_t *s7 = (const ota_image_hdr_t *)RX_START_ADDR;
    int rc = image_check(RX_START_ADDR);                       // -10..-13

    if (rc != BL_OK)
        return rc;
    return flags_append(FLAG_STATE_IMAGE_READY, s7->crc, s7->version, 0);   // 0, -20, -21, -22
}
