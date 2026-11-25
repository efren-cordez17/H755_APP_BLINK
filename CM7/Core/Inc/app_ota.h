/*
 * app_ota.h
 *
 *  the app's side of an update. The app checks the image in bank 2 S7 and
 *  adds an IMAGE_READY record; the bootloader does everything else at the next reset.
 */

#ifndef INC_APP_OTA_H_
#define INC_APP_OTA_H_

#define APP_MAGIC	0xABCDEFAB

/* Checks the image in bank 2 S7 (same check as the bootloader's step A, without the
   vector check) and adds IMAGE_READY with its CRC and version. Never erases anything.
   0 = recorded: reset to install. -10..-13 image check failed, -20..-22 flag log. */
int app_request_update(void);

#endif /* INC_APP_OTA_H_ */
