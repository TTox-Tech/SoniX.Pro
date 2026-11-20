# FxSound issue inventory

**Snapshot of 20 November 2026** · TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

The discovery review covered 433 issues in the upstream tracker, including 167 open and 266 closed. The snapshot excluded 210 pull requests. Each row has one primary topic chosen for this review. Counts describe reports and can include several reports about the same behaviour. An issue link opens the current upstream discussion. The URL-only title in #538 is described in words. [FxSound tracker](https://github.com/fxsound2/fxsound-app/issues)

For the Linux product decisions and the experiments behind them, see the [product requirements](../PRD.md) and [source audit](../CODEBASE-AUDIT.md).

| Primary topic | Open | Closed | Total |
|---|---:|---:|---:|
| Desktop controls &amp; accessibility | 22 | 58 | 80 |
| Output routing &amp; device recovery | 23 | 55 | 78 |
| Install, update &amp; distribution | 19 | 43 | 62 |
| EQ, effects &amp; preset data | 14 | 25 | 39 |
| Volume, fidelity &amp; delay | 23 | 14 | 37 |
| Stability, CPU &amp; graphics | 7 | 28 | 35 |
| Channels, formats &amp; multiple outputs | 22 | 5 | 27 |
| Sleep, login &amp; remote sessions | 11 | 13 | 24 |
| Application compatibility &amp; inputs | 15 | 5 | 20 |
| Platforms, development &amp; licensing | 11 | 8 | 19 |
| Unclear or miscellaneous | 0 | 12 | 12 |

## Desktop controls & accessibility

| Issue | Upstream title | Status at review |
|---|---|---|
| [#664](https://github.com/fxsound2/fxsound-app/issues/664) | Auto-Start Function | open |
| [#630](https://github.com/fxsound2/fxsound-app/issues/630) | Default Monitor Wrong Monitor | open |
| [#628](https://github.com/fxsound2/fxsound-app/issues/628) | Change font sizes for JUCE 9 rendering | closed |
| [#627](https://github.com/fxsound2/fxsound-app/issues/627) | Remove modal loops | closed |
| [#618](https://github.com/fxsound2/fxsound-app/issues/618) | Please add an option to disable the animation | open |
| [#603](https://github.com/fxsound2/fxsound-app/issues/603) | Garbled text appears in the duplicate export prompt when using Simplified Chinese | closed |
| [#602](https://github.com/fxsound2/fxsound-app/issues/602) | Arabic text rendering issue: letters are disconnected and written backwards | closed |
| [#596](https://github.com/fxsound2/fxsound-app/issues/596) | FxSound notifications don't show over many windows in fullscreen? | open |
| [#582](https://github.com/fxsound2/fxsound-app/issues/582) | \[BUG/FEATURE\] Allow FxSound to stay completely inactive until manually launched (On-Demand Mode) | open |
| [#524](https://github.com/fxsound2/fxsound-app/issues/524) | Keyboard Shortcuts only work when turned ON | closed |
| [#523](https://github.com/fxsound2/fxsound-app/issues/523) | bug: keyboard shortcuts not working | closed |
| [#522](https://github.com/fxsound2/fxsound-app/issues/522) | Could you add a toggle switch to the system tray icon settings to select whether to prompt for activation? | open |
| [#520](https://github.com/fxsound2/fxsound-app/issues/520) | Is there a way to configure system tray icon to show preset name on hover? | open |
| [#518](https://github.com/fxsound2/fxsound-app/issues/518) | Need a different icon on the taskbar | open |
| [#516](https://github.com/fxsound2/fxsound-app/issues/516) | Customizable timeout for pop-up notifications | open |
| [#515](https://github.com/fxsound2/fxsound-app/issues/515) | Add separate enable/disable commands and a silent startup parameter for automation | closed |
| [#514](https://github.com/fxsound2/fxsound-app/issues/514) | App scaling is not responsive/adaptable | open |
| [#511](https://github.com/fxsound2/fxsound-app/issues/511) | Translate not 100% in PT | closed |
| [#488](https://github.com/fxsound2/fxsound-app/issues/488) | Please add more space to the Output Device Preference block | closed |
| [#486](https://github.com/fxsound2/fxsound-app/issues/486) | GUI window isn't resizeable | closed |
| [#476](https://github.com/fxsound2/fxsound-app/issues/476) | FxSound icon doesn't appear in dark themes on Windows 11 | closed |
| [#469](https://github.com/fxsound2/fxsound-app/issues/469) | Text isn't visible when changing themes | closed |
| [#462](https://github.com/fxsound2/fxsound-app/issues/462) | \[1.2.5.0\] The Vietnamese language is incorrect | closed |
| [#451](https://github.com/fxsound2/fxsound-app/issues/451) | 主界面空白bug | closed |
| [#450](https://github.com/fxsound2/fxsound-app/issues/450) | 界面bug | closed |
| [#449](https://github.com/fxsound2/fxsound-app/issues/449) | Feature Request: Customizable Color Theme for Equalizer Indicators and Buttons in FxSound | open |
| [#407](https://github.com/fxsound2/fxsound-app/issues/407) | Doesn't minimize to tray. Closes instead | closed |
| [#392](https://github.com/fxsound2/fxsound-app/issues/392) | Suggestions for UI/Buttons (1.2.1.0) | closed |
| [#371](https://github.com/fxsound2/fxsound-app/issues/371) | v1.1.34 does not adjust text to the fixed width as advertised | open |
| [#366](https://github.com/fxsound2/fxsound-app/issues/366) | Notification Area Icon Not Consistently Shown After Automated Launch | open |
| [#359](https://github.com/fxsound2/fxsound-app/issues/359) | \[REQ\] Can you add silent startup? whenever i restart the fx sound pops up  , can we have a option to enable/disable | closed |
| [#357](https://github.com/fxsound2/fxsound-app/issues/357) | Does not run at system startup | closed |
| [#353](https://github.com/fxsound2/fxsound-app/issues/353) | Mute button faster appear on screen | closed |
| [#352](https://github.com/fxsound2/fxsound-app/issues/352) | Granular Control for Keyboard Shortcuts | closed |
| [#343](https://github.com/fxsound2/fxsound-app/issues/343) | Unable to open the app from system tray | closed |
| [#342](https://github.com/fxsound2/fxsound-app/issues/342) | Could you modify the notifications' time on screen | open |
| [#315](https://github.com/fxsound2/fxsound-app/issues/315) | Old keyboard shortcut still active | closed |
| [#299](https://github.com/fxsound2/fxsound-app/issues/299) | last update break shortcut to swap channel audio | closed |
| [#294](https://github.com/fxsound2/fxsound-app/issues/294) | Last update messing with G-Helper | closed |
| [#291](https://github.com/fxsound2/fxsound-app/issues/291) | \[Feature Request\] Different waveform visualizers to choose from | open |
| [#274](https://github.com/fxsound2/fxsound-app/issues/274) | Windows Notification still not showing when changing output device - v1.1.30.0 \| Not even showing in windows settings as app with notifications | closed |
| [#243](https://github.com/fxsound2/fxsound-app/issues/243) | version 1.1.28.0 - fails to pop up-slide out notification on Playback Device change | closed |
| [#239](https://github.com/fxsound2/fxsound-app/issues/239) | Arabic and Persian localizations are  unusable | closed |
| [#231](https://github.com/fxsound2/fxsound-app/issues/231) | custom shortcuts | closed |
| [#216](https://github.com/fxsound2/fxsound-app/issues/216) | Feature Request: Add "Run on Start" Option | closed |
| [#214](https://github.com/fxsound2/fxsound-app/issues/214) | usage mode alternative (allow multiple instances) | open |
| [#204](https://github.com/fxsound2/fxsound-app/issues/204) | How to turn off startup | closed |
| [#195](https://github.com/fxsound2/fxsound-app/issues/195) | FXSound Not Opening On Top Of Other Windows When Opening By Clicking SysTray App | closed |
| [#193](https://github.com/fxsound2/fxsound-app/issues/193) | 希望任务栏里的LOGO能在透明任务栏的情况下，变透明 | open |
| [#188](https://github.com/fxsound2/fxsound-app/issues/188) | Bring back the built-in notification bubble | closed |
| [#182](https://github.com/fxsound2/fxsound-app/issues/182) | Requesting to add Custom Preset shortcuts option | open |
| [#171](https://github.com/fxsound2/fxsound-app/issues/171) | Hotkeys for presets and Dropdown language selector. | closed |
| [#149](https://github.com/fxsound2/fxsound-app/issues/149) | Start in tray | closed |
| [#148](https://github.com/fxsound2/fxsound-app/issues/148) | The UI has become more terrible | closed |
| [#127](https://github.com/fxsound2/fxsound-app/issues/127) | Translation | closed |
| [#124](https://github.com/fxsound2/fxsound-app/issues/124) | Explorer Crash - System Tray (Notification Area) Icon Does NOT Come Backup | closed |
| [#116](https://github.com/fxsound2/fxsound-app/issues/116) | FX Sound shows notification 3 times in a row | open |
| [#113](https://github.com/fxsound2/fxsound-app/issues/113) | Clicking the X button from the alt-tab screen quits FxSound | closed |
| [#103](https://github.com/fxsound2/fxsound-app/issues/103) | I can't assign keyboard shortcuts ctrl+alt+O/P/L | closed |
| [#95](https://github.com/fxsound2/fxsound-app/issues/95) | New shortcuts modifiers conflicts with games | closed |
| [#93](https://github.com/fxsound2/fxsound-app/issues/93) | Not minimising from taskbar icon | closed |
| [#78](https://github.com/fxsound2/fxsound-app/issues/78) | System tray icon changes according to FxSound status on/off/processing | closed |
| [#62](https://github.com/fxsound2/fxsound-app/issues/62) | @ sign is disabled when using shotcuts  | closed |
| [#59](https://github.com/fxsound2/fxsound-app/issues/59) | Let the UI remember its user-chosen position on the screen at all times, also after exiting or closing the program | closed |
| [#58](https://github.com/fxsound2/fxsound-app/issues/58) | Inquiry about FxSound Automation Capabilities | closed |
| [#53](https://github.com/fxsound2/fxsound-app/issues/53) | Conflict(s) between certain key combinations/symbols and FxSound's (customizable) shortcuts | closed |
| [#47](https://github.com/fxsound2/fxsound-app/issues/47) | Prevent unnecessary UI layout shift between turning on and off | closed |
| [#44](https://github.com/fxsound2/fxsound-app/issues/44) | Notifications re-enabled on windows 10 after being disabled | closed |
| [#43](https://github.com/fxsound2/fxsound-app/issues/43) | Curious Bug | closed |
| [#42](https://github.com/fxsound2/fxsound-app/issues/42) | Program Not Minimizable On Windows | closed |
| [#38](https://github.com/fxsound2/fxsound-app/issues/38) | Adding an option to select which alphabets and fonts are installed | open |
| [#30](https://github.com/fxsound2/fxsound-app/issues/30) | Missing Title in AutoIt Window Info Tool | closed |
| [#27](https://github.com/fxsound2/fxsound-app/issues/27) | Command Line Interface controls (CLI) for FxSound | closed |
| [#26](https://github.com/fxsound2/fxsound-app/issues/26) | Allowing users to change the color of FxSound's UI / allowing users to design, select, and share "Skins" for FxSound | closed |
| [#25](https://github.com/fxsound2/fxsound-app/issues/25) | Size of FxSound's User Interface | closed |
| [#24](https://github.com/fxsound2/fxsound-app/issues/24) | Adding the possibility to pin the UI into place | closed |
| [#18](https://github.com/fxsound2/fxsound-app/issues/18) | Adding an option in the Settings to enable/disable Launch of FxSound upon Startup | open |
| [#17](https://github.com/fxsound2/fxsound-app/issues/17) | Several remaining issues for users with visibility issues who are combining FxSound with a screen reader | open |
| [#6](https://github.com/fxsound2/fxsound-app/issues/6) | (Re-)adding an option to cycle Presets backwards via the Shortcuts | closed |
| [#3](https://github.com/fxsound2/fxsound-app/issues/3) | Adding options to the Settings menu which allow users to enable/disable/customize FxSound's notifications | closed |

## Output routing & device recovery

| Issue | Upstream title | Status at review |
|---|---|---|
| [#686](https://github.com/fxsound2/fxsound-app/issues/686) | After connecting the Bluetooth speaker, the audio output does not automatically switch to the Bluetooth speaker | open |
| [#673](https://github.com/fxsound2/fxsound-app/issues/673) | Default device when reset computer | open |
| [#666](https://github.com/fxsound2/fxsound-app/issues/666) | Select an audio input and control automatic default-output routing | open |
| [#645](https://github.com/fxsound2/fxsound-app/issues/645) | Any audio endpoint change (e.g. monitor audio device on screen sleep/wake) restarts the whole processing loop, even for unused devices | open |
| [#640](https://github.com/fxsound2/fxsound-app/issues/640) | No Sound - Can silently fail | open |
| [#633](https://github.com/fxsound2/fxsound-app/issues/633) | Disable FXsound for select output devices | open |
| [#631](https://github.com/fxsound2/fxsound-app/issues/631) | "Unable to play processed audio" on every output since the Sept 2026 Windows update, even though every WASAPI step succeeds | open |
| [#629](https://github.com/fxsound2/fxsound-app/issues/629) | Option to disable output device preference | open |
| [#577](https://github.com/fxsound2/fxsound-app/issues/577) | switch and disconnect | open |
| [#542](https://github.com/fxsound2/fxsound-app/issues/542) | Bluetooth/headphone bug | closed |
| [#519](https://github.com/fxsound2/fxsound-app/issues/519) | Remove uninstalled devices from FXSound listing in "settings, Audio" | closed |
| [#503](https://github.com/fxsound2/fxsound-app/issues/503) | \[Bug\] Regression / Default Device not Working (1.2.8.0) | closed |
| [#500](https://github.com/fxsound2/fxsound-app/issues/500) | Removed device stays selected as output device, and hence audio dies. | closed |
| [#493](https://github.com/fxsound2/fxsound-app/issues/493) | \[Bug\] Audio output device not restored to default after closing FxSound | closed |
| [#490](https://github.com/fxsound2/fxsound-app/issues/490) | Bluetooth audio device not automatically switched onto | closed |
| [#487](https://github.com/fxsound2/fxsound-app/issues/487) | FxSound 1.2.8.0 beta crashes when disabling then re-enabling Bluetooth(added .dmp and logs) | closed |
| [#483](https://github.com/fxsound2/fxsound-app/issues/483) | Startup Issue | closed |
| [#474](https://github.com/fxsound2/fxsound-app/issues/474) | a few solutions to the issue im facing. | open |
| [#473](https://github.com/fxsound2/fxsound-app/issues/473) | Choose Order of Preferred Outputs | closed |
| [#470](https://github.com/fxsound2/fxsound-app/issues/470) | \[1.2.6.0\] Can't change output when SoundFX off | closed |
| [#468](https://github.com/fxsound2/fxsound-app/issues/468) | \[Bug\] Audio playback is interrupted when connecting input device. | open |
| [#467](https://github.com/fxsound2/fxsound-app/issues/467) | FxSound not working ONLY with my headphones | closed |
| [#458](https://github.com/fxsound2/fxsound-app/issues/458) | Default Sound Output Hierarchy | closed |
| [#457](https://github.com/fxsound2/fxsound-app/issues/457) | Sound output switches and doesn't go back. Default output device doesn't work | closed |
| [#453](https://github.com/fxsound2/fxsound-app/issues/453) | System audio output device can be changed when FxSound is off -small bug | closed |
| [#452](https://github.com/fxsound2/fxsound-app/issues/452) | Preferred output prioritization | closed |
| [#442](https://github.com/fxsound2/fxsound-app/issues/442) | Sometimes FXSound switch the sounds to play on one earphone (Headset) only! | open |
| [#432](https://github.com/fxsound2/fxsound-app/issues/432) | Slow automatic switching to AirPods output after connection | closed |
| [#419](https://github.com/fxsound2/fxsound-app/issues/419) | HDMI Audio Source switches when Display shuts off | closed |
| [#410](https://github.com/fxsound2/fxsound-app/issues/410) | remove Output devices you do not wish to toggle between like Soundswitch | open |
| [#406](https://github.com/fxsound2/fxsound-app/issues/406) | FXSound does not accurately update to list all the connected audio devices if an audio device has been turned on and off | closed |
| [#405](https://github.com/fxsound2/fxsound-app/issues/405) | Priority stack for audio output | closed |
| [#395](https://github.com/fxsound2/fxsound-app/issues/395) | Latest version 1.1.35 - cannot switch device | closed |
| [#369](https://github.com/fxsound2/fxsound-app/issues/369) | Audio options | closed |
| [#367](https://github.com/fxsound2/fxsound-app/issues/367) | Second default output device | closed |
| [#362](https://github.com/fxsound2/fxsound-app/issues/362) | FX sound not keeping "Preferred output settings" on Restart of system | closed |
| [#361](https://github.com/fxsound2/fxsound-app/issues/361) | \[Bug\] SoundSwitch conflict, can't change output device outside fxsound | open |
| [#351](https://github.com/fxsound2/fxsound-app/issues/351) | Displaying multiple connection methods at once without a drop-down list | open |
| [#345](https://github.com/fxsound2/fxsound-app/issues/345) | Default Audio Device lost (after Update?) | closed |
| [#341](https://github.com/fxsound2/fxsound-app/issues/341) | Output devices gets removed from the list | closed |
| [#336](https://github.com/fxsound2/fxsound-app/issues/336) | can you make the output persist even when it's disconnected | closed |
| [#328](https://github.com/fxsound2/fxsound-app/issues/328) | Unhandled Exception Changing Audio Driver | open |
| [#305](https://github.com/fxsound2/fxsound-app/issues/305) | New Update creates 2 output devices | closed |
| [#296](https://github.com/fxsound2/fxsound-app/issues/296) | \[Feature Request\] "Tier list" of output devices, rather than a single preferred output | closed |
| [#295](https://github.com/fxsound2/fxsound-app/issues/295) | Fxsound doesn't detect headphones when you connect them. | closed |
| [#277](https://github.com/fxsound2/fxsound-app/issues/277) | Bluetooth Paired Device Does Not Auto-Switch When Connected | closed |
| [#269](https://github.com/fxsound2/fxsound-app/issues/269) | Audio device bug | closed |
| [#246](https://github.com/fxsound2/fxsound-app/issues/246) | No Automatic Switching When New Device Connected (Updated) | closed |
| [#220](https://github.com/fxsound2/fxsound-app/issues/220) | Automatic peripheral device recognition | closed |
| [#218](https://github.com/fxsound2/fxsound-app/issues/218) | automatically switch to newly connected output device | closed |
| [#206](https://github.com/fxsound2/fxsound-app/issues/206) | Fails with Bluetooth headphones | closed |
| [#201](https://github.com/fxsound2/fxsound-app/issues/201) | Fails during headphones jack in / jack out | closed |
| [#197](https://github.com/fxsound2/fxsound-app/issues/197) | Preferred Audio Device Not Being Honored | closed |
| [#183](https://github.com/fxsound2/fxsound-app/issues/183) | Not switching to Earphone/Headphone automatically | closed |
| [#170](https://github.com/fxsound2/fxsound-app/issues/170) | Automatic output device switch is GONE  | closed |
| [#166](https://github.com/fxsound2/fxsound-app/issues/166) | Application crashing while connecting to Bluetooth headphones \| Windows 11 | closed |
| [#154](https://github.com/fxsound2/fxsound-app/issues/154) | Audio output doesn't change when headphone plug in | closed |
| [#141](https://github.com/fxsound2/fxsound-app/issues/141) | FxSound audio device bug | closed |
| [#129](https://github.com/fxsound2/fxsound-app/issues/129) | fx device audio favorability | closed |
| [#125](https://github.com/fxsound2/fxsound-app/issues/125) | Audio output switches automatically to native device speakers. | open |
| [#117](https://github.com/fxsound2/fxsound-app/issues/117) | Fx sound cant troubleshoot on windows 11, | open |
| [#115](https://github.com/fxsound2/fxsound-app/issues/115) | Detecting device change | closed |
| [#114](https://github.com/fxsound2/fxsound-app/issues/114) | A checkbox to disable itself when a specific audio device is playing | open |
| [#109](https://github.com/fxsound2/fxsound-app/issues/109) | USB headset not listed as output device in FXSound | closed |
| [#106](https://github.com/fxsound2/fxsound-app/issues/106) | Not having it as driver all the time and an option to really close the app | closed |
| [#104](https://github.com/fxsound2/fxsound-app/issues/104) | FxSound keeps switching sound devices when idle | open |
| [#102](https://github.com/fxsound2/fxsound-app/issues/102) | Headphone detection issue | closed |
| [#101](https://github.com/fxsound2/fxsound-app/issues/101) | No sound when FxSound is running | closed |
| [#86](https://github.com/fxsound2/fxsound-app/issues/86) | Hands-Free output not showing up for bluetooth headphones | closed |
| [#65](https://github.com/fxsound2/fxsound-app/issues/65) | Automatically switch to newly connected device doesn't work | closed |
| [#55](https://github.com/fxsound2/fxsound-app/issues/55) | Keeps switching to Oculus Virtual Device | open |
| [#40](https://github.com/fxsound2/fxsound-app/issues/40) | Bluetooth Audio Connects/disconnects = FXS App Crashes and/or hangs, often audio drops &amp; diffucult to get audio via FXS to work again... | open |
| [#39](https://github.com/fxsound2/fxsound-app/issues/39) | Allow me to pick a virtual channel to alter without chnaging my default output device | open |
| [#28](https://github.com/fxsound2/fxsound-app/issues/28) | "Oops! There's an issue with your playback device settings." \[a.k.a. Oops Error\] | closed |
| [#21](https://github.com/fxsound2/fxsound-app/issues/21) | Various issues with Bluetooth | closed |
| [#15](https://github.com/fxsound2/fxsound-app/issues/15) | Loss of Windows (11) system sounds after installing FxSound | closed |
| [#10](https://github.com/fxsound2/fxsound-app/issues/10) | Adding a "Preferred/Priority Device" option | closed |
| [#9](https://github.com/fxsound2/fxsound-app/issues/9) | Adding an Auto-Switch option for Presets and/or Playback Devices | closed |

## Install, update & distribution

| Issue | Upstream title | Status at review |
|---|---|---|
| [#692](https://github.com/fxsound2/fxsound-app/issues/692) | \[Driver\] HVCI / Memory Integrity compatibility: executable NonPagedPool allocations in fxvad.sys | open |
| [#680](https://github.com/fxsound2/fxsound-app/issues/680) | fxsound updates | closed |
| [#644](https://github.com/fxsound2/fxsound-app/issues/644) | changelog | closed |
| [#638](https://github.com/fxsound2/fxsound-app/issues/638) | FXUPDATER 1.16 SCANNING AS A VIRUS | open |
| [#632](https://github.com/fxsound2/fxsound-app/issues/632) | \[Feature Request\] Add an option to skip creating a desktop shortcut | open |
| [#597](https://github.com/fxsound2/fxsound-app/issues/597) | Update to 1.2.13 fails with digital signature mismatch error | open |
| [#594](https://github.com/fxsound2/fxsound-app/issues/594) | I am unable to download fxsound | closed |
| [#589](https://github.com/fxsound2/fxsound-app/issues/589) | \[BUG\] Installer starts the \`FxSound.exe\` as an Admin | closed |
| [#545](https://github.com/fxsound2/fxsound-app/issues/545) | ARM64 Virtual Driver Conflict with Qualcomm Aqstic causes Invisible System Tray Icon | open |
| [#526](https://github.com/fxsound2/fxsound-app/issues/526) | Bug: Releases not shipped correctly and causes users stuck on version 1.2.6 | closed |
| [#508](https://github.com/fxsound2/fxsound-app/issues/508) | DOWNLOAD FOR WINDOWS (INTEL/AMD X86/X64) DOESN'T WORK | closed |
| [#502](https://github.com/fxsound2/fxsound-app/issues/502) | Fxsound website | closed |
| [#499](https://github.com/fxsound2/fxsound-app/issues/499) | \[REQ\] Portable versions | open |
| [#494](https://github.com/fxsound2/fxsound-app/issues/494) | Untrusted impersonation of the project at fxsound.org | open |
| [#485](https://github.com/fxsound2/fxsound-app/issues/485) | 软件安装失败 | open |
| [#480](https://github.com/fxsound2/fxsound-app/issues/480) | \[1.2.6.0\] Invalid URLs at Settings - Help | closed |
| [#464](https://github.com/fxsound2/fxsound-app/issues/464) | Never update I guess | closed |
| [#437](https://github.com/fxsound2/fxsound-app/issues/437) | "update" pop-up showing without any interaction | closed |
| [#431](https://github.com/fxsound2/fxsound-app/issues/431) | \[1.2.3.0\] Auto-Update Issue to Beta/Pre-Release | closed |
| [#416](https://github.com/fxsound2/fxsound-app/issues/416) | FX Sound 1.2.1.0 | closed |
| [#413](https://github.com/fxsound2/fxsound-app/issues/413) | old laptop with win 8.1.1 wont runlatest version | closed |
| [#411](https://github.com/fxsound2/fxsound-app/issues/411) | Disable update check on startup. | closed |
| [#409](https://github.com/fxsound2/fxsound-app/issues/409) | Suggestions for the update function | open |
| [#400](https://github.com/fxsound2/fxsound-app/issues/400) | Update Dialog Pops Under | closed |
| [#396](https://github.com/fxsound2/fxsound-app/issues/396) | Annoying Update popup | closed |
| [#394](https://github.com/fxsound2/fxsound-app/issues/394) | Update install fails with Error: Update installation failed | closed |
| [#386](https://github.com/fxsound2/fxsound-app/issues/386) | GetSystemMetricsForDpi/USER32.DLL | closed |
| [#384](https://github.com/fxsound2/fxsound-app/issues/384) | Updater steals focus | closed |
| [#374](https://github.com/fxsound2/fxsound-app/issues/374) | Version 1.1.34.0 not working on Win 7 32bit | closed |
| [#370](https://github.com/fxsound2/fxsound-app/issues/370) | Why do you add the stupid exe files into git repo ? | open |
| [#365](https://github.com/fxsound2/fxsound-app/issues/365) | FxSound源代码问题 | closed |
| [#348](https://github.com/fxsound2/fxsound-app/issues/348) | fixed with reboot- sorry - install script error Windows 11 24H2 | closed |
| [#334](https://github.com/fxsound2/fxsound-app/issues/334) | Diable the update notification. | closed |
| [#326](https://github.com/fxsound2/fxsound-app/issues/326) | Winget shows upgradable, reports success, doesn't upgrade | open |
| [#307](https://github.com/fxsound2/fxsound-app/issues/307) | FxSound does not start at windows startup (lastest version only) | closed |
| [#298](https://github.com/fxsound2/fxsound-app/issues/298) | Why with EACH update this software insists on setting up an autorun without asking the user or giving an option in Settings?? 🤦🏻 | closed |
| [#297](https://github.com/fxsound2/fxsound-app/issues/297) | fxsound latest updates gives major error, says vijay files missing | closed |
| [#287](https://github.com/fxsound2/fxsound-app/issues/287) | Append version number to build artifacts | open |
| [#244](https://github.com/fxsound2/fxsound-app/issues/244) | Driver Signature failed Error Code 52 Version: 1.1.28.0 | closed |
| [#237](https://github.com/fxsound2/fxsound-app/issues/237) | +ProductVeraion = 1.1.28.0 | closed |
| [#227](https://github.com/fxsound2/fxsound-app/issues/227) | Disable check for updates / auto download and install updates | closed |
| [#205](https://github.com/fxsound2/fxsound-app/issues/205) | FXSound v1.1.27.0 reinstalled 10/11/2024 will now ONLY run as administrator | closed |
| [#203](https://github.com/fxsound2/fxsound-app/issues/203) | cant update | closed |
| [#185](https://github.com/fxsound2/fxsound-app/issues/185) | Can't install (cabinet file  might be corrupted) | closed |
| [#184](https://github.com/fxsound2/fxsound-app/issues/184) | Where can I download old versions of fxSound? | closed |
| [#172](https://github.com/fxsound2/fxsound-app/issues/172) | Options for start with windows and auto update check | closed |
| [#163](https://github.com/fxsound2/fxsound-app/issues/163) | Upon scanning shows as a malware and trojan on virustotal.com, is the software shady or not safe? | closed |
| [#162](https://github.com/fxsound2/fxsound-app/issues/162) | Error writing to file | open |
| [#153](https://github.com/fxsound2/fxsound-app/issues/153) | Settings file not found! | closed |
| [#152](https://github.com/fxsound2/fxsound-app/issues/152) | Provide an installer for Fxsound at GitHub releases | closed |
| [#146](https://github.com/fxsound2/fxsound-app/issues/146) | 1.1.25.0 &amp; Windows 7 | open |
| [#138](https://github.com/fxsound2/fxsound-app/issues/138) | Website does not mention Supported Operating Systems | closed |
| [#122](https://github.com/fxsound2/fxsound-app/issues/122) | How does installer works? | closed |
| [#119](https://github.com/fxsound2/fxsound-app/issues/119) | winget not receiving updates? | open |
| [#105](https://github.com/fxsound2/fxsound-app/issues/105) | Allow to change installation path | open |
| [#79](https://github.com/fxsound2/fxsound-app/issues/79) | .ttf files in Windows start menu | closed |
| [#63](https://github.com/fxsound2/fxsound-app/issues/63) | Automatic reinstallation | open |
| [#50](https://github.com/fxsound2/fxsound-app/issues/50) | Install Error v1.1.20.0 | closed |
| [#31](https://github.com/fxsound2/fxsound-app/issues/31) | A non-exhaustive list of user-reported installation errors | open |
| [#16](https://github.com/fxsound2/fxsound-app/issues/16) | Multiple users have complained about (false-positives of) Trojans reported via a scan of the FxSound .exe's through VirusTotal.com | open |
| [#11](https://github.com/fxsound2/fxsound-app/issues/11) | Chinese users cannot download the Bonus Presets | closed |
| [#2](https://github.com/fxsound2/fxsound-app/issues/2) | The Check for updates option in the Settings menu opens the Changelog webpage instead of updating FxSound | closed |

## EQ, effects & preset data

| Issue | Upstream title | Status at review |
|---|---|---|
| [#610](https://github.com/fxsound2/fxsound-app/issues/610) | Lack of clarity regarding internal processing - feedback &amp; suggestions for advanced users + offer to help w/ documentation | open |
| [#601](https://github.com/fxsound2/fxsound-app/issues/601) | 9 band equalizer published presets | open |
| [#598](https://github.com/fxsound2/fxsound-app/issues/598) | \[BUG\] FXSound v1.2.13 doesn't visually show the correct Hz settings | closed |
| [#588](https://github.com/fxsound2/fxsound-app/issues/588) | Preset lost for reconnected device | closed |
| [#552](https://github.com/fxsound2/fxsound-app/issues/552) | Feature Request: Optional Music Post-Processing / Mastering (FxSound Support) | open |
| [#521](https://github.com/fxsound2/fxsound-app/issues/521) | Switching Equalizer modes - the graph is not reflected correctly | closed |
| [#498](https://github.com/fxsound2/fxsound-app/issues/498) | \[REQ\] Integrated realtime IR convolver | open |
| [#497](https://github.com/fxsound2/fxsound-app/issues/497) | \[REQ\] 3rd-party audio plugins support | open |
| [#472](https://github.com/fxsound2/fxsound-app/issues/472) | Custom EQ profile displayed as flat and isn’t applied to sound after update until switching profiles | closed |
| [#446](https://github.com/fxsound2/fxsound-app/issues/446) | Pitch Shift for audio | open |
| [#439](https://github.com/fxsound2/fxsound-app/issues/439) | Linke Device with an EQ Preset | closed |
| [#430](https://github.com/fxsound2/fxsound-app/issues/430) | \[Feature Request\] Add Invert Polarity | open |
| [#425](https://github.com/fxsound2/fxsound-app/issues/425) | Eq band settings per channel / side / (left right) | open |
| [#414](https://github.com/fxsound2/fxsound-app/issues/414) | Add option to set automatic default profiles when connecting/disconnecting Bluetooth headsets | closed |
| [#408](https://github.com/fxsound2/fxsound-app/issues/408) | Add auto-apply presets to their device | closed |
| [#403](https://github.com/fxsound2/fxsound-app/issues/403) | \[BUG\] Chosen preset EQ reverts to \`Default\` EQ after installation | closed |
| [#401](https://github.com/fxsound2/fxsound-app/issues/401) | On/Off depending which device is connected | closed |
| [#398](https://github.com/fxsound2/fxsound-app/issues/398) | Auto switch presets with different output devices | closed |
| [#358](https://github.com/fxsound2/fxsound-app/issues/358) | Add option to set different preset for different output devices and a preference order instead of preferred device | closed |
| [#335](https://github.com/fxsound2/fxsound-app/issues/335) | Overwrite preset button after changes | closed |
| [#289](https://github.com/fxsound2/fxsound-app/issues/289) | v1.1.31.0 upgrade overwrites custom, saved presets :( | closed |
| [#284](https://github.com/fxsound2/fxsound-app/issues/284) | SET MAIN PARAMETERS WITH VALUES 1 TO 10 INSTEAD 13 TO 127 | open |
| [#232](https://github.com/fxsound2/fxsound-app/issues/232) | Need an axis of sound frequency | open |
| [#222](https://github.com/fxsound2/fxsound-app/issues/222) | "Reset presets to factory defaults" is grayed out | closed |
| [#217](https://github.com/fxsound2/fxsound-app/issues/217) | Adjust the overall volume of the output (increase or decrease) without adjusting a single frequency band | closed |
| [#187](https://github.com/fxsound2/fxsound-app/issues/187) | boost frequencies below 86 hz | closed |
| [#167](https://github.com/fxsound2/fxsound-app/issues/167) | Link eq preset to a device | closed |
| [#165](https://github.com/fxsound2/fxsound-app/issues/165) | Preset Devices | closed |
| [#130](https://github.com/fxsound2/fxsound-app/issues/130) | Preset gets randomized after restarting computer | closed |
| [#107](https://github.com/fxsound2/fxsound-app/issues/107) | Empty presets list after starting up Windows | closed |
| [#67](https://github.com/fxsound2/fxsound-app/issues/67) | When naming a preset, if you use special char, it prompts strange error message | closed |
| [#61](https://github.com/fxsound2/fxsound-app/issues/61) | Allow locking a preset to a particular device | closed |
| [#48](https://github.com/fxsound2/fxsound-app/issues/48) | Adding a zero-processing Preset to the default Presets | closed |
| [#36](https://github.com/fxsound2/fxsound-app/issues/36) | Preset Select: Vocal &amp; Instrumental Splitter | open |
| [#35](https://github.com/fxsound2/fxsound-app/issues/35) | Important Headphone Features Suggestion | open |
| [#23](https://github.com/fxsound2/fxsound-app/issues/23) | Requests for the addition of a virtual PreAmp to FxSound | open |
| [#22](https://github.com/fxsound2/fxsound-app/issues/22) | Adding/creating AutoEq (headphone) presets for FxSound | open |
| [#13](https://github.com/fxsound2/fxsound-app/issues/13) | Adding bands to the Equalizer to allow control of frequencies below 86 Hz | closed |
| [#5](https://github.com/fxsound2/fxsound-app/issues/5) | Expanding the number of Presets able to be saved within FxSound's main interface beyond 10 | closed |

## Volume, fidelity & delay

| Issue | Upstream title | Status at review |
|---|---|---|
| [#679](https://github.com/fxsound2/fxsound-app/issues/679) | \[feature request\] adjust audio delay | open |
| [#655](https://github.com/fxsound2/fxsound-app/issues/655) | \[Bug\] Device volume gets reset after adjusting in 1.2.17.0 (Beta) | open |
| [#654](https://github.com/fxsound2/fxsound-app/issues/654) | Music | open |
| [#652](https://github.com/fxsound2/fxsound-app/issues/652) | Bass being dull again | open |
| [#623](https://github.com/fxsound2/fxsound-app/issues/623) | Proposed Feature &amp; Bug Fix: Independent Volume Control (Decouple Sliders) | open |
| [#615](https://github.com/fxsound2/fxsound-app/issues/615) | 1.2.15.0 (Beta) forces the same volume level across all audio output devices | open |
| [#607](https://github.com/fxsound2/fxsound-app/issues/607) | It doesn't work well with TV.If you change the output destination back to your laptop, the volume will be 100% louder and your ears will be damaged. | open |
| [#606](https://github.com/fxsound2/fxsound-app/issues/606) | \[BUG\] Volume Mutes when changing outputs. | closed |
| [#605](https://github.com/fxsound2/fxsound-app/issues/605) | Auto Volume Level | open |
| [#557](https://github.com/fxsound2/fxsound-app/issues/557) | Fxsound and Interference with the C-Media Electronics Inc driver on the MCHOSE V9 PRO | open |
| [#543](https://github.com/fxsound2/fxsound-app/issues/543) | Add a Volume Slider to FxSound | open |
| [#504](https://github.com/fxsound2/fxsound-app/issues/504) | \[Bug\] When using a separate DAC, the volume cannot be adjusted in 1.2.9.0 | open |
| [#501](https://github.com/fxsound2/fxsound-app/issues/501) | FXSound enters persistent audio stutter after second audio reset on HDMI display reconnect (LG TV) | open |
| [#496](https://github.com/fxsound2/fxsound-app/issues/496) | \[Bug\] System sounds reset to max volume | closed |
| [#459](https://github.com/fxsound2/fxsound-app/issues/459) | fxsound sometimes dampens audio | open |
| [#385](https://github.com/fxsound2/fxsound-app/issues/385) | option to disable normalisation | closed |
| [#377](https://github.com/fxsound2/fxsound-app/issues/377) | Installed new version, now all sound output volumes are barely hearable even at maximum settings | closed |
| [#333](https://github.com/fxsound2/fxsound-app/issues/333) | A lot of audio clicking | open |
| [#329](https://github.com/fxsound2/fxsound-app/issues/329) | Program does not respect volume setting when using DSound | open |
| [#292](https://github.com/fxsound2/fxsound-app/issues/292) | Echo appeared after version update | closed |
| [#285](https://github.com/fxsound2/fxsound-app/issues/285) | The audio output latency is extremely high | closed |
| [#262](https://github.com/fxsound2/fxsound-app/issues/262) | Cloud 3 Wireless Issue | open |
| [#261](https://github.com/fxsound2/fxsound-app/issues/261) | Add Auto (or manual) preamp to prevent sound from going over 0db | closed |
| [#236](https://github.com/fxsound2/fxsound-app/issues/236) | When Vocalist Sing | closed |
| [#221](https://github.com/fxsound2/fxsound-app/issues/221) | Too much delay in the sound when fxsound is on | open |
| [#210](https://github.com/fxsound2/fxsound-app/issues/210) | integrated with realtek driver for better Latency. | closed |
| [#196](https://github.com/fxsound2/fxsound-app/issues/196) | Loud Scratching Sound When Playing Sound After Idle Period | open |
| [#192](https://github.com/fxsound2/fxsound-app/issues/192) | Sound delay in games with BT  | open |
| [#177](https://github.com/fxsound2/fxsound-app/issues/177) | 多软件同时播放时,声音大小在个软件中不一致 | closed |
| [#173](https://github.com/fxsound2/fxsound-app/issues/173) | i am frustrated during my online classes due to some unwanted frequencies or buzzing sounds  | open |
| [#164](https://github.com/fxsound2/fxsound-app/issues/164) | 音频削波问题 Audio Clipping issue | closed |
| [#112](https://github.com/fxsound2/fxsound-app/issues/112) | Adding a Pre-gain Option and Audio Clipping Lights | open |
| [#108](https://github.com/fxsound2/fxsound-app/issues/108) | i don't get boost volume at all | closed |
| [#91](https://github.com/fxsound2/fxsound-app/issues/91) | Concept | open |
| [#46](https://github.com/fxsound2/fxsound-app/issues/46) | Delay on Modifying Sound | closed |
| [#45](https://github.com/fxsound2/fxsound-app/issues/45) | Crackling/popping sound when FXsound is running. | closed |
| [#29](https://github.com/fxsound2/fxsound-app/issues/29) | Various types of distorted audio after installing FxSound \[stutters, glitches, lags, pops, clicks, cracks, echoes ...\] | open |

## Stability, CPU & graphics

| Issue | Upstream title | Status at review |
|---|---|---|
| [#671](https://github.com/fxsound2/fxsound-app/issues/671) | High idle CPU usage in FxSound.exe (~18% of one core) when no audio is playing | open |
| [#670](https://github.com/fxsound2/fxsound-app/issues/670) | 1.2.16 APO runs inside audiodg.exe on the real endpoint in shared mode, causing CPU-bound game stutter; closing the app does not remove it | closed |
| [#661](https://github.com/fxsound2/fxsound-app/issues/661) | Notification spam / UI loop occurs when no input sources are available | open |
| [#626](https://github.com/fxsound2/fxsound-app/issues/626) | Use CPU rendering through JUCE | closed |
| [#580](https://github.com/fxsound2/fxsound-app/issues/580) | High CPU usage and memory leak when the last active physical output device disconnects. | open |
| [#517](https://github.com/fxsound2/fxsound-app/issues/517) | This software makes my Windows 10 freeze a lot | closed |
| [#513](https://github.com/fxsound2/fxsound-app/issues/513) | High CPU usage by Windows Audio service after disconnecting Bluetooth headphones | closed |
| [#510](https://github.com/fxsound2/fxsound-app/issues/510) | \[Bug\] New Crashes in Latest Version (LOG/DMP) (1.2.8.0) | closed |
| [#495](https://github.com/fxsound2/fxsound-app/issues/495) | \[Bug\] Сonsumption CPU | closed |
| [#471](https://github.com/fxsound2/fxsound-app/issues/471) | 1.2.7.0 regressions | closed |
| [#429](https://github.com/fxsound2/fxsound-app/issues/429) | All versions after 1.1.33.0 force the permanenet use of discrete video card, due to an excessive demand on video resources | closed |
| [#423](https://github.com/fxsound2/fxsound-app/issues/423) | Possible Memory Leak | open |
| [#421](https://github.com/fxsound2/fxsound-app/issues/421) | how to make it use only CPU and not GPU | closed |
| [#418](https://github.com/fxsound2/fxsound-app/issues/418) | How to prohibit the use of GPU? | closed |
| [#402](https://github.com/fxsound2/fxsound-app/issues/402) | \[1.2.5.0\] Win11 25H2 / More crashes as usual | open |
| [#397](https://github.com/fxsound2/fxsound-app/issues/397) | GPU utilization | closed |
| [#382](https://github.com/fxsound2/fxsound-app/issues/382) | Crush app after install | closed |
| [#379](https://github.com/fxsound2/fxsound-app/issues/379) | fx sound crashes and only shows  tray icon dmp attachedfile | closed |
| [#376](https://github.com/fxsound2/fxsound-app/issues/376) | idk why but its using my gpu at all times..... | closed |
| [#363](https://github.com/fxsound2/fxsound-app/issues/363) | Crash issue across multiple versions | closed |
| [#327](https://github.com/fxsound2/fxsound-app/issues/327) | FxSound Crash on open | closed |
| [#318](https://github.com/fxsound2/fxsound-app/issues/318) | I get "Unhandled Exception" errors regularly (almost daily) on Windows 11 24H2 (Build 26100.3775) | closed |
| [#288](https://github.com/fxsound2/fxsound-app/issues/288) | WIndows Settings freezes after going into Sound Output properties | open |
| [#278](https://github.com/fxsound2/fxsound-app/issues/278) | error when starting fx sound | closed |
| [#271](https://github.com/fxsound2/fxsound-app/issues/271) | Crash when launch with last update =&gt; FXsound 1.1.30.0 | closed |
| [#267](https://github.com/fxsound2/fxsound-app/issues/267) | Crash at launch v1.1.30.0 | closed |
| [#263](https://github.com/fxsound2/fxsound-app/issues/263) | Spectrum Is Laging | closed |
| [#256](https://github.com/fxsound2/fxsound-app/issues/256) | crash | closed |
| [#245](https://github.com/fxsound2/fxsound-app/issues/245) | FxSound Window Lagging When Visualizer Is Open | closed |
| [#234](https://github.com/fxsound2/fxsound-app/issues/234) | 1.1.28.0 Unhandled Exception. | closed |
| [#212](https://github.com/fxsound2/fxsound-app/issues/212) | Cannot run FXdiag.exe from elevated Command Prompt | closed |
| [#208](https://github.com/fxsound2/fxsound-app/issues/208) | Excessive CPU consumption . | closed |
| [#131](https://github.com/fxsound2/fxsound-app/issues/131) | \[1.1.23\] App crash after settings window | closed |
| [#110](https://github.com/fxsound2/fxsound-app/issues/110) | Memory and CPU hog | open |
| [#69](https://github.com/fxsound2/fxsound-app/issues/69) | Crash if Windows Audio service is stopped | closed |

## Channels, formats & multiple outputs

| Issue | Upstream title | Status at review |
|---|---|---|
| [#614](https://github.com/fxsound2/fxsound-app/issues/614) | 5.1/7.1 Support | closed |
| [#576](https://github.com/fxsound2/fxsound-app/issues/576) | WaveOut4/5 (kX 10k2.5 Audio (3553) - Generic) | open |
| [#570](https://github.com/fxsound2/fxsound-app/issues/570) | Surround Sound Upsampling (2.0 &gt; 5.1) | open |
| [#546](https://github.com/fxsound2/fxsound-app/issues/546) | Add Channel Swap (Left/Right) Functionality | open |
| [#475](https://github.com/fxsound2/fxsound-app/issues/475) | I need more options for bit depth and sample rate adjustment | open |
| [#461](https://github.com/fxsound2/fxsound-app/issues/461) | \[1.2.5.0\] Surround Sound / Still Wrong Speaker Mapping in Windows | open |
| [#460](https://github.com/fxsound2/fxsound-app/issues/460) | 音频采样率和位深 | open |
| [#435](https://github.com/fxsound2/fxsound-app/issues/435) | Please add multiple output and input option | open |
| [#434](https://github.com/fxsound2/fxsound-app/issues/434) | Artifacts and popping from Rear left and right on 5.1 sound system after latest update. | open |
| [#415](https://github.com/fxsound2/fxsound-app/issues/415) | Option to swap right and left channel for each device | open |
| [#378](https://github.com/fxsound2/fxsound-app/issues/378) | ASIO4all or any ASIO output doesn't work with fxsound | open |
| [#354](https://github.com/fxsound2/fxsound-app/issues/354) | \[REQ\] Extra Audio Output, Independent Reverse Audio Toggle | open |
| [#312](https://github.com/fxsound2/fxsound-app/issues/312) | Swapping audio sides | open |
| [#252](https://github.com/fxsound2/fxsound-app/issues/252) | option for control level of each speaker (right and left) | open |
| [#209](https://github.com/fxsound2/fxsound-app/issues/209) | Improve capability needed | open |
| [#199](https://github.com/fxsound2/fxsound-app/issues/199) | add stereo sound  | closed |
| [#194](https://github.com/fxsound2/fxsound-app/issues/194) | Please add support for 5.1 and 7.1 Surround Sound | open |
| [#186](https://github.com/fxsound2/fxsound-app/issues/186) | GoXLR / Multi-channel support | open |
| [#175](https://github.com/fxsound2/fxsound-app/issues/175) | Add Stereo support | closed |
| [#144](https://github.com/fxsound2/fxsound-app/issues/144) | Output to multiple speakers at the same time | open |
| [#98](https://github.com/fxsound2/fxsound-app/issues/98) | Surround Sound \| 5.1 \| Side speakers instead of rear speakers in speaker configuration | open |
| [#92](https://github.com/fxsound2/fxsound-app/issues/92) | Missing a crucial feature or function on driver side! | closed |
| [#87](https://github.com/fxsound2/fxsound-app/issues/87) | Add support for Mono (single-channel) devices to FxSound | closed |
| [#57](https://github.com/fxsound2/fxsound-app/issues/57) | can you connect to 2 different devices at the same time | open |
| [#56](https://github.com/fxsound2/fxsound-app/issues/56) | Left/Right Balance control disappears from Windows Sound after installing FxSound | open |
| [#33](https://github.com/fxsound2/fxsound-app/issues/33) | The Last of Us - Part I | open |
| [#12](https://github.com/fxsound2/fxsound-app/issues/12) | Difficulties with Surround Sound setups and software | open |

## Sleep, login & remote sessions

| Issue | Upstream title | Status at review |
|---|---|---|
| [#656](https://github.com/fxsound2/fxsound-app/issues/656) | FxSound changes default sound device from headphones to speakers after being locked/standby | open |
| [#650](https://github.com/fxsound2/fxsound-app/issues/650) | FxSound interupts audio for a moment when going to and waking from Standby(not Sleep; just monitor off) | open |
| [#646](https://github.com/fxsound2/fxsound-app/issues/646) | \[BUG\] Playback Device Select chooses the wrong Audio Device on Wake | open |
| [#595](https://github.com/fxsound2/fxsound-app/issues/595) | \[Bug\] Switch the output device when the monitor wakes from sleep | open |
| [#551](https://github.com/fxsound2/fxsound-app/issues/551) | RegisterSuspendResumeNotification | closed |
| [#550](https://github.com/fxsound2/fxsound-app/issues/550) | FxSound crash in a Remote Desktop session | closed |
| [#492](https://github.com/fxsound2/fxsound-app/issues/492) | \[Bug\] FxSound prevents PC from entering sleep mode | closed |
| [#491](https://github.com/fxsound2/fxsound-app/issues/491) | \[Bug\] FxSound resets output device when connecting/disconnecting via RDP | closed |
| [#463](https://github.com/fxsound2/fxsound-app/issues/463) | Failure to recover from standby | open |
| [#448](https://github.com/fxsound2/fxsound-app/issues/448) | FXSound is supressing Windows Startup Sound | closed |
| [#443](https://github.com/fxsound2/fxsound-app/issues/443) | Windows Remote App ( android) messees up FXSound | open |
| [#436](https://github.com/fxsound2/fxsound-app/issues/436) | Automatic turn sound on even if it was off before monitor standby | open |
| [#412](https://github.com/fxsound2/fxsound-app/issues/412) | FXSound does not keep device in the standby mode | closed |
| [#387](https://github.com/fxsound2/fxsound-app/issues/387) | FxSound error after remote desktop connection | closed |
| [#372](https://github.com/fxsound2/fxsound-app/issues/372) | fxsound can’t keeping the preferred output(bluetooth device) after system wake up from sleep mode | closed |
| [#360](https://github.com/fxsound2/fxsound-app/issues/360) | Monitor Sleep Mode Removes Output as Option, Requires Restart | closed |
| [#270](https://github.com/fxsound2/fxsound-app/issues/270) | Crashes when remote desktop | closed |
| [#250](https://github.com/fxsound2/fxsound-app/issues/250) | When the monitor is turned off, the sound stops completely | open |
| [#213](https://github.com/fxsound2/fxsound-app/issues/213) | After hibernatoin there is a need to restart the program | open |
| [#202](https://github.com/fxsound2/fxsound-app/issues/202) | When the screen is suspended, the sound stops for a moment | open |
| [#200](https://github.com/fxsound2/fxsound-app/issues/200) | FxSound unmutes my laptop after coming out of sleep/hibernation | closed |
| [#198](https://github.com/fxsound2/fxsound-app/issues/198) | in version 1.1.27.0 --------- i make the app run as AutoStart when i start windows ----------- i have two issues ------1-sometimes i have to close the app and open it again to recognize the headphone ---------2-sometimes it doesn't switch to my headphone automatic although i choose it as preferred output | closed |
| [#89](https://github.com/fxsound2/fxsound-app/issues/89) | Orderly shutdown of FxSound after screensaver/long period of inactivity | open |
| [#37](https://github.com/fxsound2/fxsound-app/issues/37) | Issues with Display Off / Standby / Sleep Mode | closed |

## Application compatibility & inputs

| Issue | Upstream title | Status at review |
|---|---|---|
| [#669](https://github.com/fxsound2/fxsound-app/issues/669) | Dosen't work with SB XG6 portable soundcard after update to 1.2.16.0 | open |
| [#574](https://github.com/fxsound2/fxsound-app/issues/574) | FxSound bug with Screen Livestream | open |
| [#561](https://github.com/fxsound2/fxsound-app/issues/561) | Cannot make work with steelseries sonar | closed |
| [#530](https://github.com/fxsound2/fxsound-app/issues/530) | Feature request: Per-app volume and mute control | open |
| [#505](https://github.com/fxsound2/fxsound-app/issues/505) | Please add a mic volume boost feature | open |
| [#478](https://github.com/fxsound2/fxsound-app/issues/478) | Not work in "PUBG" | closed |
| [#404](https://github.com/fxsound2/fxsound-app/issues/404) | Kodi - Версия: 21.2 | open |
| [#346](https://github.com/fxsound2/fxsound-app/issues/346) | Plex and other video pausing when fx sound selected for audio device | open |
| [#337](https://github.com/fxsound2/fxsound-app/issues/337) | Uninstalling FxSound causes Equalizer APO to stop applying EQ settings (please please please look this up developers) | open |
| [#309](https://github.com/fxsound2/fxsound-app/issues/309) | FxSound does not have effect in Dota 2. | open |
| [#301](https://github.com/fxsound2/fxsound-app/issues/301) | Latest Version (1.1.31.0) does not work with Rocket League (maybe other software?) | open |
| [#235](https://github.com/fxsound2/fxsound-app/issues/235) | Add filters to microphone/recording devices | open |
| [#230](https://github.com/fxsound2/fxsound-app/issues/230) | ew Input Device Microphone   | open |
| [#179](https://github.com/fxsound2/fxsound-app/issues/179) | Doesn't work on Chome | closed |
| [#121](https://github.com/fxsound2/fxsound-app/issues/121) | FxSound Blocking Spotify Audio Playback | closed |
| [#118](https://github.com/fxsound2/fxsound-app/issues/118) | Would like to add microphone noise cancellation | open |
| [#90](https://github.com/fxsound2/fxsound-app/issues/90) | FX Sound on Windows 10 and using SDRadio Ver 0.99 | open |
| [#60](https://github.com/fxsound2/fxsound-app/issues/60) | a confusing bug | closed |
| [#34](https://github.com/fxsound2/fxsound-app/issues/34) | Spotify issues | open |
| [#20](https://github.com/fxsound2/fxsound-app/issues/20) | Various issues combining FxSound with live chat apps | open |

## Platforms, development & licensing

| Issue | Upstream title | Status at review |
|---|---|---|
| [#685](https://github.com/fxsound2/fxsound-app/issues/685) | Permission to redistribute the FxSound virtual audio driver with fxsound-linux (soon CrossFX) | closed |
| [#668](https://github.com/fxsound2/fxsound-app/issues/668) | Permission &amp; collaboration request — FxSound driver for SONVECT | closed |
| [#639](https://github.com/fxsound2/fxsound-app/issues/639) | Linux Native Please, for Arch/CachyOS | open |
| [#625](https://github.com/fxsound2/fxsound-app/issues/625) | Fix compiler warnings | closed |
| [#624](https://github.com/fxsound2/fxsound-app/issues/624) | Migrate to JUCE 9 | closed |
| [#544](https://github.com/fxsound2/fxsound-app/issues/544) | I like the previous versions | closed |
| [#528](https://github.com/fxsound2/fxsound-app/issues/528) | Need Linux version and other versions | open |
| [#477](https://github.com/fxsound2/fxsound-app/issues/477) | Mac users also deserve real music. | open |
| [#433](https://github.com/fxsound2/fxsound-app/issues/433) | \[PRESS\] First Independent Professional Article About FxSound | closed |
| [#399](https://github.com/fxsound2/fxsound-app/issues/399) | apk want | open |
| [#347](https://github.com/fxsound2/fxsound-app/issues/347) | Suggestion: Isolate DSP part of FxSound in portable C library for others to use. | open |
| [#319](https://github.com/fxsound2/fxsound-app/issues/319) | Linux Variant | open |
| [#317](https://github.com/fxsound2/fxsound-app/issues/317) | Requesting to compile the application for Linux | open |
| [#290](https://github.com/fxsound2/fxsound-app/issues/290) | MAC OS NATIVE VERSION PLEASE I LOVE THE SOFTWARE ON WINDOWS BUT NEED FOR ON MAC | open |
| [#233](https://github.com/fxsound2/fxsound-app/issues/233) | Enable build without FxSound install as prerequisite | closed |
| [#215](https://github.com/fxsound2/fxsound-app/issues/215) | Make a MAC OS Version please  | open |
| [#140](https://github.com/fxsound2/fxsound-app/issues/140) | Bring FxSound to Xbox | open |
| [#19](https://github.com/fxsound2/fxsound-app/issues/19) | Creating alternative versions of FxSound for other operating systems | open |
| [#14](https://github.com/fxsound2/fxsound-app/issues/14) | Merge the strings repo into this one | closed |

## Unclear or miscellaneous

| Issue | Upstream title | Status at review |
|---|---|---|
| [#538](https://github.com/fxsound2/fxsound-app/issues/538) | Link to the upstream issue form (URL title) | closed |
| [#512](https://github.com/fxsound2/fxsound-app/issues/512) | feature | closed |
| [#509](https://github.com/fxsound2/fxsound-app/issues/509) | Too buggy | closed |
| [#454](https://github.com/fxsound2/fxsound-app/issues/454) | Code | closed |
| [#445](https://github.com/fxsound2/fxsound-app/issues/445) | 11 | closed |
| [#444](https://github.com/fxsound2/fxsound-app/issues/444) | audio | closed |
| [#427](https://github.com/fxsound2/fxsound-app/issues/427) | trers | closed |
| [#364](https://github.com/fxsound2/fxsound-app/issues/364) | Bug report | closed |
| [#268](https://github.com/fxsound2/fxsound-app/issues/268) | NA | closed |
| [#241](https://github.com/fxsound2/fxsound-app/issues/241) | L9 | closed |
| [#240](https://github.com/fxsound2/fxsound-app/issues/240) | L8 | closed |
| [#123](https://github.com/fxsound2/fxsound-app/issues/123) | audio | closed |
