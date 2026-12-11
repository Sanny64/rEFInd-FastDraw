# ToDo List

## rEFind tasks
- [x] Create a FastDraw patch for rEFInd 0.13.2 that removes the dual sweep drawing effect and implements a single sweep drawing mechanism.
- [x] Create a benchmark test to measure the performance improvement of the FastDraw patch compared to the original rEFInd drawing mechanism.
- [x] Optimize both config files for rEFInd and the "Finn Term" theme.

## theme tasks
- [x] The writing in the "Finn Term" theme is currently not appearing as expected. The text is green instead of purple. Inverting the colors scheme as attempted in `source/patches/themes/refind-finn-term/fix-menu-font-colors.patch` did not actually fix the issue. Further investigation is needed to determine the root cause of the color discrepancy and implement a proper fix.

## bug fixing tasks

- [ ] Windows boot problem: When selecting windows to boot, multiple black boxes appear on the screen until it eventually boots into windows. Though this issue is not an issue with booting the system it doesn't look good and is a visual bug that needs to be fixed. Further investigation is needed to determine the root cause of the black boxes appearing on the screen and implement a proper fix.
- [ ] Linux boot problem: When selecting Linux to boot, the system doesn't indicate that Linux is actually booting. It takes a few seconds before the system eventually boots into Linux, whereas for windows it at least shows a loading indicator.

## cleanup tasks
- [ ] Remove the `source/patches/themes/refind-finn-term/fix-menu-font-colors.patch` file as it is not actually fixing the issue with the text. And replace it with a working fix once found.
- [ ] Remove the `source/patches/themes/refind-finn-term/fix-menu-font-colors.patch` file as it is not actually fixing the issue with the text. And replace it with a working fix once found.
- [ ] Verify that only source patches are being used that actually fix the issues. All other experiments can be removed. For that matter each current change must be verified independently.

## verification
- [ ] Let the user verify that the FastDraw patch is working as intended and that the performance improvement is noticeable without any unwanted behavior.