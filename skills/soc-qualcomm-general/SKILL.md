---
name: soc-qualcomm-general
description:
---

# General Qualcomm SoC

## Glossary

| Word | Meaning |
|------|---------|
| ACDB | Audio Calibration Database |
| ADSP | Audio DSP |
| APQ | Application Processor Qualcomm |
| APSS | Application Processor Subsystem |
| CAF | CodeAurora Forum |
| CDP | Core Development Platform |
| CLO | CodeLinaro |
| FFBM | Fast Factory Boot Mode |
| LPASS | Low Power Audio Subsystem |
| MBA | Modem Boot Authenticator |
| MDM | Mobile Data Modem |
| MDSS | Mobile Display Subsystem |
| MSS | Modem Subsystem |
| MTP | Mobile Test Platform |
| NoC | Network-on-chip |
| PIL | Peripheral Image Loader |
| QCA | Qualcomm Atheros |
| QDCM | Qualcomm Display Color Manager |
| QPST | Qualcomm Product Support Tool |
| QRD | Qualcomm Reference Design |
| QSD | Qualcomm Snapdragon |
| QSEE | Qualcomm Secure Execution Environment |
| QTI | Qualcomm Technologies Inc |
| QUIC / QUICINC | Qualcomm Innovation Center |
| RPM | Resource Power Manager |
| SDM | Snapdragon Mobile |
| SMC | Secure Monitor Call |
| SMMU | System Memory Management Unit |
| SSR | Subsystem Restart |
| TLMM | Top-Level Mode Multiplexer |
| VFE | Video Front-End |
| WCNSS | Wireless Connectivity Subsystem |

Some Chinese blogs records more of these.

## SoC families and generations

## Open-source releases

## Android device trees in the BSP

## About the proprietary BSP

## SoC kernel upgrades

## Major evolves in the software stack and BSP

// TODO

lk and uefi, mdss and drm, camera_v2 and camx, prima and qcacld, techpack, out-of-tree kernel modules and dts

## Common partition layout

## LineageOS forks of Qualcomm OSS components

## Common Qualcomm base kernels maintained by LineageOS

## Using shared Qualcomm components in a LineageOS device tree

`$(call inherit-product, hardware/qcom-caf/common/common.mk)`

`include device/qcom/sepolicy`
