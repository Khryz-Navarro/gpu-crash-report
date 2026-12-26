# GPU crash report: Acer Predator PHN16-71 with RTX 4050

25 December 2026, updated 26 December 2026

For the short version, read the [blog post](https://khryz-navarro.github.io/gpu-crash-report/).

## Verdict

**This is a hardware fault.** The RTX 4050 corrupts data in its own video memory (VRAM). A direct test caught it three times in 14 minutes, at normal temperatures and light load. Healthy video memory should give no errors.

Reinstalling drivers cannot repair it. Slowing the video memory has hidden it so far: at 6001 MHz there were no errors in the same memory test, in 5.6 hours of God of War and No Man's Sky over two days or in 15 minutes of heavy Blender work.

| Question | Answer | How sure |
| --- | --- | --- |
| Is the GPU's video memory faulty? | Yes | Caught by a direct test, three times |
| Is the system RAM faulty too? | Possibly | Not proven, only partly tested |
| Could software alone explain the crashes? | Very unlikely | Same errors under three drivers, in eight games and Blender |
| Was it overclocking? | No | The memory failed at its factory speed, and the errors began before Turbo mode was first used |
| Does slower video memory stop the crashes? | So far, yes | 5.6 hours of God of War and No Man's Sky over two days, and Blender |

## How to fix it

Only step 1 has been tried so far. Back up important files first: crashes like these can damage files, and Windows already found and repaired file system damage on drive C: on 14 and 15 November.

### 1. Slow the video memory (free, temporary)

Open PowerShell as administrator:

```powershell
nvidia-smi -lmc 6001
```

This lowers the video memory from 8001 to 6001 MHz, which costs about 25% of its bandwidth. The driver reports that this GPU supports the change. A restart undoes it, and so does `nvidia-smi -rmc`. The memory then no longer slows down when idle, so expect shorter battery life: the GPU drew about 9 W doing nothing.

Then play something that used to crash quickly, such as God of War.

- **Crashes stop:** keep the lower speed until the laptop is repaired. Try 7001 for better performance.
- **Crashes continue:** go to step 2.

A lower memory speed helped two of the six owners with video memory errors found in the research, so this is worth testing but not certain.

**Results so far, 26 December:** no errors at 6001 MHz in [the memory test](#the-same-test-with-slower-memory), in [God of War and Blender](#god-of-war-and-blender-with-slower-memory), in [another 3.6 hours of God of War](#36-hours-of-god-of-war-without-an-error) or in [an hour of No Man's Sky](#an-hour-of-no-mans-sky-without-an-error).

**Keeping it after a restart:** on this laptop, a scheduled task now runs the command at startup, at sign-in and after waking. After a full restart, and again after hibernation, the memory was at 6001 MHz without any manual step, and it stayed there at 98% GPU load. The first seconds after waking were not recorded, and ordinary sleep has not been checked separately.

### 2. Install Acer's own NVIDIA driver

Every driver used on this Windows install was newer than the one Acer supplies. One owner of the same laptop with the same error numbers says Acer's driver, together with a CPU microcode update, stopped the crashes.

1. Open [Acer's PHN16-71 download page](https://www.acer.com/us-en/support/product-support/PHN16-71/downloads) and press **Load More** under Drivers.
2. Download **VGA Driver (RTX 4050)** and **VGA Utility**, both version 31.0.15.5176 (NVIDIA 551.76).
3. Remove the current NVIDIA driver, install these two, and stop the NVIDIA app from updating them.

Some new games may ask for a newer driver.

### 3. Test the system RAM overnight (free)

Run [MemTest86](https://www.memtest86.com/) from a USB stick for at least four passes. Do this before paying for any repair. Let it finish: in [one RTX 5080 case](https://www.xda-developers.com/claude-blamed-my-rtx-5080s-vram-for-crashes-but-the-real-culprit-was-far-more-surprising/), bad RAM showed up only after five hours of clean passes.

- **Any error:** the RAM is faulty too. Test each stick alone, then replace the pair with a matched kit. A 2x8 GB kit was listed at about $181 to $274 in December 2026.
- **No errors:** the RAM is probably fine, and the GPU is the main suspect for everything.

### 4. Warranty or main board repair (permanent)

The GPU, its video memory and the CPU are soldered to one board, so the lasting fix is a repair or a new board.

- Check the warranty by serial number on [Acer's lookup page](https://service.acer.com/warranty/en/US).
- One US seller lists the matching board (NB.QLT11.001) at $449.99 before labour.
- Avoid reballing (resoldering the chip). It failed in both cases found.

### Not worth doing

- Reinstalling recent NVIDIA drivers. The errors continued under all three versions used.
- Installing Intel's newest graphics driver. Acer lists the version already installed.

## The laptop

| Part | Details |
| --- | --- |
| Model | Acer Predator Helios Neo 16, PHN16-71 |
| CPU | Intel Core i5-13500HX (family 6, model 191, stepping 2, microcode 0x35) |
| GPU | NVIDIA GeForce RTX 4050 Laptop, 6 GB, video BIOS 95.07.19.00.25 |
| NVIDIA driver | 617.14 |
| Intel graphics driver | 31.0.101.4146 |
| RAM | Two different 8 GB DDR5-4800 sticks: Samsung M425R1GB4BB0-CQKOL and Micron MTC4C10163S1SC48BA1 |
| Internal drives | HFS512GEJ9X125N (512 GB) and Kingston SNV2S1000G (1 TB), both reported healthy |
| BIOS | 1.20, installed by Windows Update on 14 August 2026 |
| Windows | 11 Pro 26H2, build 26300.10251 |

## What the logs show

### NVIDIA errors

Windows logged **2,624 NVIDIA driver errors** on 19 days between 6 September and 14:19 on 25 December 2026, including **113 full driver resets**. Five more errors followed at 14:26, before the video memory was slowed down. None have been logged since, as of 18:16 on 26 December.

| Event | Count | Meaning |
| --- | --- | --- |
| 13 | 1,893 | The GPU hit invalid instructions or data, for example "Illegal Instruction Encoding" and "Out Of Range Register" |
| 153 | 632 | GPU errors and driver resets |
| 14 | 99 | GPU error with only raw codes |

The shader errors were spread evenly over all 10 of the GPU's core clusters, at 112 to 126 each when counted. One broken core would show up in one place. An even spread suggests every core was being fed bad data.

**The same errors appeared under three drivers:**

| Driver | In use | Errors |
| --- | --- | --- |
| 566.14 | Until 6 September | 48 |
| 616.64 | 6 to 24 September | 545 |
| 617.14 | Since 24 September | 2,031 |

**They also appeared in very different programs:**

| Running at the time | Errors |
| --- | --- |
| God of War | 1,155 |
| Ori and the Will of the Wisps | 494 |
| Dota 2 | 227 |
| The Forest | 203 |
| dirttown | 99 |
| The Witcher 3 | 95 |
| PUBG | 16 |
| Euro Truck Simulator 2 | 13 |
| Blender | 9 |
| Other Steam programs | 10 |
| No Steam program running | 303 |

At the normal memory speed, God of War was started 68 times for 5.7 hours in total, or about 5 minutes per start. Of those sessions, 44 logged GPU errors, and another five ended with the whole PC restarting, three of them with a blue screen.

### Blue screens

There were **19 blue screens with 10 different codes**. Eight came on days with no NVIDIA errors at all.

| Date | Code | Name | NVIDIA errors that day |
| --- | --- | --- | --- |
| 6 Sep | 0xF7 | DRIVER_OVERRAN_STACK_BUFFER | 423 |
| 24 Sep | 0x3B | SYSTEM_SERVICE_EXCEPTION | 136 |
| 1 Oct | 0x50 | PAGE_FAULT_IN_NONPAGED_AREA (nvlddmkm.sys) | 144 |
| 3 Oct | 0x1E | KMODE_EXCEPTION_NOT_HANDLED | 231 |
| 4 Oct | 0x3B | SYSTEM_SERVICE_EXCEPTION | 133 |
| 6 Oct | 0x119 | VIDEO_SCHEDULER_INTERNAL_ERROR | 230 |
| 8 Oct | 0x139 | KERNEL_SECURITY_CHECK_FAILURE | 659 |
| 8 Oct | 0x119 | VIDEO_SCHEDULER_INTERNAL_ERROR | 659 |
| 17 Oct | 0x9F | DRIVER_POWER_STATE_FAILURE | 0 |
| 12 Nov | 0x119 | VIDEO_SCHEDULER_INTERNAL_ERROR | 91 |
| 16 Nov | 0x44 | MULTIPLE_IRP_COMPLETE_REQUESTS | 0 |
| 22 Nov | 0x3B | SYSTEM_SERVICE_EXCEPTION | 0 |
| 27 to 28 Nov | 0x116 (five times) | VIDEO_TDR_FAILURE in the Intel graphics driver | 0 |
| 16 Dec | 0x12B | FAULTY_HARDWARE_CORRUPTED_PAGE | 106 |
| 17 Dec | 0x139 | KERNEL_SECURITY_CHECK_FAILURE | 5 |

## The tests

### Video memory

The test fills 4 GB of video memory with known data, reads it back and compares every word. The GPU creates and checks the data itself, so no game is involved and the data normally never passes through system RAM.

| Run | Seconds | Passes over 4 GB | Pause before reading | Wrong words |
| --- | --- | --- | --- | --- |
| 1 | 20 | 95 | 0.15 s | **1** |
| 2 | 40 | 524 | 0.02 s | 0 |
| 3 | 50 | 219 | 0.15 s | **7** |
| 4 | 55 | 241 | 0.15 s | 0 |
| 5 | 110 | 461 | 0.15 s | 0 |
| 6 | 20 | 94 | 0.15 s | 0 |
| 7 | 8 | 27 | 0.15 s | 0 |
| 8 | 540 | 1,603 | 0.15 s | **1** |
| Total | 843 | 3,264 | | **9, in 3 separate events** |

The three events:

1. **Run 1:** one bit flipped (expected `6e921bec`, got `6e920bec`). It was still wrong on a second read.
2. **Run 3:** seven words came back with the same bit flipped, and 16 were wrong on the second read. The GPU's separate copy engine read the correct values, so the stored data was good and the reads were bad.
3. **Run 8:** one bit flipped (expected `14283a73`, got `14282a73`). The copy engine read the wrong value too, so the stored data was bad.

The GPU was at 67 to 70 °C, so overheating was not the trigger. No driver error was logged during any run, which means the GPU corrupts data without reporting it.

All nine wrong words:

| Run | Written | Read back | Changed bit |
| --- | --- | --- | --- |
| 1 | `6e921bec` | `6e920bec` | 12 |
| 3 | `b75f3f0c` | `b77f3f0c` | 21 |
| 3 | `a8c9c7f8` | `a8e9c7f8` | 21 |
| 3 | `1e70f4fa` | `1e50f4fa` | 21 |
| 3 | `df0faa45` | `df2faa45` | 21 |
| 3 | `f459f8be` | `f479f8be` | 21 |
| 3 | `65575372` | `65775372` | 21 |
| 3 | `5660820b` | `5640820b` | 21 |
| 8 | `14283a73` | `14282a73` | 12 |

They all sat at even positions, and only bits 12 and 21 were ever wrong. That fits a fault in the memory or its connections better than random noise, but it does not show which part failed.

### Why this is not the system RAM

In a [published RTX 5080 case](https://www.xda-developers.com/claude-blamed-my-rtx-5080s-vram-for-crashes-but-the-real-culprit-was-far-more-surprising/), Claude blamed the video memory after a test found one flipped bit. The real cause was system RAM, probably because part of the test data had been moved there. Run 8 was built to check for that:

- It recorded the read speed at the moment of the error: **118 GB/s**, then 142 GB/s on the second read.
- Two control blocks placed in system RAM read at only 9 to 11 GB/s, and the link to system RAM cannot exceed about 16 GB/s.
- The control blocks had no errors.

So the bad data was in the GPU's own memory when it was read. The test also leaves about 15% of the free video memory unused, so Windows had little reason to move a block to system RAM in between. Runs 1 and 3 did not record this. Their overall pace shows no block sat in system RAM for the whole run, but it cannot exclude a brief move.

### The same test with slower memory

Run 9 repeated the test for 15 minutes with the video memory locked to 6001 MHz.

| Memory speed | Seconds | Passes over 4 GB | Error events | Wrong words |
| --- | --- | --- | --- | --- |
| 8001 MHz (runs 1 to 8) | 843 | 3,264 | **3** | **9** |
| 6001 MHz (run 9) | 900 | 2,245 | 0 | 0 |

The GPU cores reached the same 2505 MHz as before, so the memory speed was the only setting changed. The GPU peaked at 71 °C, and no driver error was logged.

This is a good sign for the slower speed as a stopgap, but not proof. If it made no difference, a clean run this long would still happen by luck roughly 1 time in 10.

### God of War and Blender with slower memory

These ran at 6001 MHz on the evening of 25 December. The logs show no NVIDIA error, crash or blue screen.

| | 8001 MHz | 6001 MHz |
| --- | --- | --- |
| God of War | 68 sessions, 5.7 hours | 1 session, 54 minutes |
| Sessions with GPU errors or a PC restart | **49** | 0 |
| Blender | 9 errors in normal use | 0 errors in 15 minutes of heavy rendering |

- **God of War:** the game was closed normally. One session is not proof: at normal speed, one of the 68 also ran for an hour without an error. [A longer session](#36-hours-of-god-of-war-without-an-error) followed the next day. The load on the GPU during play was not recorded.
- **Blender, 12 minutes:** ten separate copies of a character with 870,000 points each used up to 5.8 of the GPU's 6 GB, at 95% average load and up to 76 °C. Six pictures were rendered 17 times in all, with Cycles and EEVEE. Every repeat matched the first version, apart from rounding differences too small to see.
- **Blender, 3 minutes:** the character's animation played in a normal Blender window while a second Blender rendered in the background. The GPU averaged 61 W and reached 85 °C.

The Blender tests were not repeated at 8001 MHz, because that could crash the PC. They show that the slower speed holds under heavy load, not that the normal speed would have failed in the same test.

### Other checks

| Check | Result |
| --- | --- |
| Shader cores, 89 runs in 6 seconds at up to 84 W | No wrong results |
| Transfers between system RAM and GPU, 24 GB | No errors |
| System RAM, 4 GB for 50 seconds | No errors |
| System RAM, 6 GB for 45 seconds | No errors |

## New results, 26 December

### 3.6 hours of God of War without an error

God of War ran from 11:09 to 14:45 with the video memory at 6001 MHz, and was closed normally. Windows logged no NVIDIA error, crash or blue screen.

| God of War | 8001 MHz | 6001 MHz |
| --- | --- | --- |
| Sessions | 68 | 2 |
| Time played | 5.7 hours | 4.5 hours |
| Sessions with GPU errors or a PC restart | **49** | 0 |
| Longest session without an error | 61 minutes | 216 minutes |

The 6001 MHz column includes the 54-minute session from 25 December.

All of these sessions used NVIDIA driver 617.14, but the ones at 8001 MHz date from October and November. Windows was upgraded to 26H2 on 20 December, between the two. The upgrade did not stop the errors: 69 more were logged on 25 December, before the memory was slowed down.

### An hour of No Man's Sky without an error

No Man's Sky ran from 16:56 to 18:00 at 6001 MHz and was closed normally. Windows logged no NVIDIA error, crash or blue screen. With God of War, that makes 5.6 hours of play at 6001 MHz without an error.

The game was set to use the RTX 4050, at 1080p with DLSS on Balanced and a limit of 60 frames per second. The load on the GPU was not recorded.

Steam's log has no earlier session of No Man's Sky, so there is no direct comparison. For scale, the eight games [listed above](#nvidia-errors) were started 226 times at 8001 MHz between 29 August and 25 December:

| Sessions at 8001 MHz | Count |
| --- | --- |
| GPU error or blue screen within 64 minutes | **141** |
| Closed sooner without a problem | 71 |
| Ran past 64 minutes without a problem | 14, nine of them dirttown |

This does not show that No Man's Sky would have failed at 8001 MHz.

### Was it overclocking?

No. Slower memory helps, so it is natural to think the memory had been running too fast. It had not:

- **The speed was normal.** 8001 MHz is the highest memory speed the driver lists for this GPU. It is the standard speed, which [Notebookcheck](https://www.notebookcheck.net/NVIDIA-GeForce-RTX-4050-Laptop-GPU-Benchmarks-and-Specs.675695.0.html) gives as "16000 effective". The memory never went above it in the runs that found wrong data.
- **The errors came before Turbo mode.** Acer's PredatorSense app supports overclocking this GPU. Its log shows Turbo first switched on at 16:19 on 6 September. The first NVIDIA error came at 14:35 that day, and 108 had been logged by the time Turbo was used.
- **Most errors came without Turbo.** The table below counts all 2,629, including the five at 14:26 on 25 December.
- **Nothing is overclocked now.** On 26 December, the driver's clock offsets read 0 for both the cores and the memory.

| PredatorSense mode | NVIDIA errors | God of War sessions at 8001 MHz |
| --- | --- | --- |
| Default | 2,254 | 68 |
| Turbo | 332 | 0 |
| Another mode | 43 | 0 |

So the slower speed does not undo an overclock. It runs the memory below its rated speed, which hides a fault.

This check has two limits. PredatorSense's log cannot show an overclock set with another tool, and Turbo has not been tested with the slower memory.

## Other suspects

| Suspect | Finding | Status |
| --- | --- | --- |
| A driver bug | Same errors under three versions released almost two years apart. All were newer than Acer's 551.76, which is untested here | Unlikely |
| A game bug | Eight games and Blender are affected | Ruled out |
| One broken GPU core | Errors are spread evenly over all clusters | Ruled out |
| CPU instability known from 13th-gen Intel chips | This CPU uses a different chip design and is not on Intel's affected list | Very unlikely |
| Internal drives | Both healthy. Apart from three retry warnings, the disk errors belong to removable drives | Very unlikely |
| Overheating | Errors appeared at 67 to 70 °C, and none at up to 85 °C with slower memory | Ruled out as the trigger |
| Overclocking | The memory failed at its factory speed, and the errors began before Turbo mode was first used ([details](#was-it-overclocking)) | Ruled out as the trigger |
| Windows 26H2 | Installed in December, after the errors began | Ruled out |
| Acer's RGB program (OpenRGB) | Crashes at most startups, not under 3D load | Very unlikely |
| BIOS 1.20 | Another owner blames it. Acer lists only a security certificate change | Weak suspect |

## Still open

- **Will the slower memory keep the crashes away?** There have been none in two days, but only God of War and No Man's Sky have had long sessions. A few weeks of normal use with more games would settle it.
- **System RAM.** Many different blue screen codes usually point to bad RAM, and Microsoft links 0x12B to corrupted memory. In the 12 solved 0x12B cases found, RAM was the cause in seven, software in five and the GPU in none. The RAM here is a mismatched pair, but it has not failed a test.
- **Can the GPU explain every blue screen?** The first one, at 00:27 on 6 September, came 14 hours before the first NVIDIA error in the log. A faulty GPU can in principle overwrite system memory. The NVIDIA driver supports a Windows protection against that, but whether it is active was not confirmed.
- **The five Intel graphics blue screens.** They began about nine hours after an Autodesk service was installed. The link is only a guess.
- **When the fault began.** The log starts on 24 August, and 6 September was the first day of heavy 3D gaming on this Windows install. The fault may be older.

## Run the tests again

You need Windows, Python with numpy, and a GTX 16 or RTX 20 series card or newer. Close all games first.

```powershell
pip install numpy
```

```powershell
python tests\gpu_check.py 900 0.1 0.15
```

```powershell
python tests\ram_check.py 4 50
```

The first number for `gpu_check.py` is the test length in seconds. Errors came about once every five minutes, so a clean run shorter than 15 minutes proves little. The test stops by itself at 86 °C.

For `ram_check.py`, the numbers are gigabytes and seconds. It covers only free memory, so it does not replace MemTest86.

## Limits of this report

- The memory test covered only 4 of the 6 GB of video memory. The Blender test used 5.8 GB, but only at the slower speed.
- The RAM tests covered at most 6 of 16 GB.
- The crash dump files were not analysed, because that needs administrator rights and a debugger.
- Forum reports are single stories, not proof.

## Sources

**Opened and checked for this report**

- [Acer's PHN16-71 downloads](https://www.acer.com/us-en/support/product-support/PHN16-71/downloads): driver and BIOS versions
- [NVIDIA forum: same laptop, same errors, possible fix](https://www.nvidia.com/en-us/geforce/forums/game-ready-drivers/13/584881/phn16-71-nvlddmkm-1531314-potential-fix/)
- [Main board price: $449.99, new, in stock](https://www.compupartsolutions.com/product/nb-qlt11-001-acer-intel-core-i5-13500hx-nvidia-geforce-rtx4050-motherboard-phn16-71-50jg/)
- [Notebookcheck: RTX 4050 Laptop specifications](https://www.notebookcheck.net/NVIDIA-GeForce-RTX-4050-Laptop-GPU-Benchmarks-and-Specs.675695.0.html): standard memory speed
- [XDA: an RTX 5080 blamed by mistake, where the cause was system RAM](https://www.xda-developers.com/claude-blamed-my-rtx-5080s-vram-for-crashes-but-the-real-culprit-was-far-more-surprising/)

**Read by research agents, not checked again**

- [Microsoft: bug check 0x12B](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/bug-check-0x12b---faulty-hardware-corrupted-page)
- [NVIDIA: how to read Xid errors](https://docs.nvidia.com/deploy/xid-errors/analyzing-xid-catalog.html) and [nvidia-smi manual](https://docs.nvidia.com/deploy/nvidia-smi/index.html)
- Intel: [affected processors](https://www.intel.com/content/www/us/en/support/articles/000024255/processors.html) and [statement on HX chips](https://community.intel.com/t5/Processors/Intel-Core-13-14th-Gen-Instability-Update-Future-Products/m-p/1627440)
- [Same CPU and GPU: a Neo 16 owner stopped the crashes by lowering core and memory speeds by 300](https://learn.microsoft.com/en-us/answers/questions/5852203/nvlddmkm-sys-error)
- [Same laptop and BIOS, unresolved](https://learn.microsoft.com/en-gb/answers/questions/6063670/recurring-gpu-timeouts-game-crashes-and-nvidia-dis)
- [Similar errors plus 0x12B, fixed by slowing the system RAM](https://learn.microsoft.com/en-us/answers/questions/3964923/nvlddmkm-event-id-153-13-and-a-warning)
- memtest_vulkan reports where a lower memory speed helped ([54](https://github.com/GpuZelenograd/memtest_vulkan/discussions/54), [49](https://github.com/GpuZelenograd/memtest_vulkan/discussions/49)) and did not ([21](https://github.com/GpuZelenograd/memtest_vulkan/discussions/21), [35](https://github.com/GpuZelenograd/memtest_vulkan/discussions/35), [79](https://github.com/GpuZelenograd/memtest_vulkan/discussions/79), [89](https://github.com/GpuZelenograd/memtest_vulkan/discussions/89))
- Failed reballing: [first case](https://github.com/GpuZelenograd/memtest_vulkan/discussions/89), [second case](https://learn.microsoft.com/en-us/answers/questions/3898838/possible-issue-with-gpu-vram-but-unable-to-identif)
- [Laptop RAM prices](https://ramradar.app/best/cheapest-ddr5-laptop-ram)

**Seen only in search results, because Acer's forum blocks automated reading**

- [Owner stable only on Acer's 551.76 driver](https://community.acer.com/en/discussion/743848/nvlddmkm-error-100-after-using-other-nvidia-gpu-drivers-other-than-the-oem-version-in-predator-phn16-71-50jg)
- [Crashes that began after BIOS 1.20](https://community.acer.com/en/discussion/742404/phn16-71-rtx-4060-gpu-crashes-nvlddmkm-livekernelevent-117-after-bios-v1-20-update)
- [Lower clocks that did not help](https://community.acer.com/en/discussion/735788/persistent-nvlddmkm-issues-on-phn16-71-tried-everything-still-no-fix-in-predator-helios-neo-16-phn16-71)

Tests and research were done with Claude Code.
