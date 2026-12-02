# OSP price sync — dry run

No catalog writes were performed.

## Summary

| Metric | Count |
|--------|------:|
| Sheet products (normalized) | 241 |
| Live products | 370 |
| MATCHED | 240 |
| — price will change | 6 |
| — price already correct | 234 |
| NEW (to create) | 0 |
| AMBIGUOUS (no auto-apply) | 1 |
| ON SITE BUT NOT IN SHEET (keep) | 129 |
| Skipped in normalize | 73 |

## 1. MATCHED (price changes only shown first)

| Live ID | Sheet name | Old | New | Changed |
|--------:|------------|----:|----:|---------|
| 377 | Netflix Premium 1 account (4K/UHD, 4 devices) for 1 month | 0.0 | None | yes |
| 378 | Netflix Premium 1 account (4K/UHD, 1 device) for 1 month | 0.0 | None | yes |
| 379 | Spotify Premium 6 months Extend your own account//new account | 0.0 | None | yes |
| 380 | Spotify Premium 12 Months Extend your own account/ new account | 0.0 | None | yes |
| 381 | Corona account and password | 0.0 | None | yes |
| 382 | Corona 12 premium commercial in user's own ID | 0.0 | None | yes |

_Plus 234 matched products already at sheet price._

## 2. NEW

| Sheet row | Name | Price | Category |
|----------:|------|------:|----------|

## 3. AMBIGUOUS

| Sheet row | Sheet name | Sheet price | Live candidate | Score | Reason |
|----------:|------------|------------:|----------------|------:|--------|
| 18 | Canva Pro private (1 Year) | 500 | Canva Pro private (1 Year) | 1.0 | Sheet lists NPR 500 for Canva Pro private 1 Year; shared 1 Year is NPR 4000 — likely typo |

## 4. ON SITE BUT NOT IN SHEET

Listed only — will **not** be deleted or hidden.

| ID | Name | Price | Category |
|---:|------|------:|----------|
| 55 | Office 2016 professional plus bind for windows | 8550.0 | office-2016-2013-2010 |
| 56 | Office 2016 Professional Plus Key (5 PC) | 6750.0 | office-2016-2013-2010 |
| 65 | Project professional 2019 bind key 1 PC | 3150.0 | project |
| 97 | Autodesk AutoCAD commercial 1 Year | 91530.0 | design-architecture-software |
| 134 | Adobe Creative Cloud all apps Enterprise 12 months | 21000.0 | adobe-products |
| 141 | Adobe Acrobat Pro DC 2019 Lifetime Windows | 27918.0 | adobe-products |
| 146 | CorelDraw 2024 Windows Preactivated | 9306.0 | coreldraw |
| 1 | Windows 11 Pro Retail Key | 549.0 | windows |
| 2 | Windows 10 Pro Retail Key | 549.0 | windows |
| 4 | MS Office 2021 Pro Plus | 449.0 | ms-office |
| 5 | Office 365 Pro Plus ??? 5 Devices | 349.0 | ms-office |
| 7 | Quick Heal Total Security 1 User 1 Year | 1299.0 | antivirus |
| 8 | K7 Total Security 1 User 1 Year | 499.0 | antivirus |
| 200 | Windows 10 pro activation code | 1000.0 | windows |
| 27 | Windows 10/11 Home OEM Key (1 PC) | 1200.0 | windows |
| 28 | Office 365 A3 5 users PC/Mac (Account+Password) | 600.0 | microsoft-365-office-365 |
| 30 | Office 365 E3 MSDN Administrator account with 25 users | 360000.0 | microsoft-365-office-365 |
| 31 | Office 365 Personal 1TB 1Year (Key to Extend) | 13500.0 | microsoft-365-office-365 |
| 32 | Office 365 Family 6 users 6TB 1Year Global license | 24000.0 | microsoft-365-office-365 |
| 33 | Office 365 Family 6 users 6TB 1Year (key to Extend) | 15000.0 | microsoft-365-office-365 |
| 34 | Microsoft 365 Business Premium Global Admin 10 users | 150000.0 | microsoft-365-office-365 |
| 45 | Office 2021 Home Business Key 1 PC/Mac (Bind Account) | 81000.0 | office-2021 |
| 50 | Office 2019 professional plus key for 5 devices | 11700.0 | office-2019 |
| 51 | Office 2019 Home Business Key 1 PC/Mac (Bind Account) | 45000.0 | office-2019 |
| 52 | Office 2019 Home Business Key (1 PC) | 13500.0 | office-2019 |
| 57 | Office 2016 Home Business Key (1 MAC Bind Account) | 6300.0 | office-2016-2013-2010 |
| 58 | Office 2016 Home Student Key (1 PC) | 3060.0 | office-2016-2013-2010 |
| 59 | Office 2013 Professional Plus Key (5 PC) | 5400.0 | office-2016-2013-2010 |
| 60 | Office 2010 Professional Plus Key (5 PC) | 5400.0 | office-2016-2013-2010 |
| 61 | Project standard 2024 (5 pc) | 27000.0 | project |
| 64 | Project Professional 2021 Key (5 PC) | 2700.0 | project |
| 66 | Project Professional 2019 Key (2 PC) | 1800.0 | project |
| 67 | Project Professional 2016 Key (2 PC) | 1800.0 | project |
| 68 | Visio Professional 2024 Key (5 PC) | 27000.0 | visio |
| 69 | Visio Professional 2024 Bind Key for 1 pc | 15750.0 | visio |
| 70 | Visio Professional 2021 Key (2 PC) | 1800.0 | visio |
| 71 | Visio Professional 2019 Bind Key 1 PC | 3600.0 | visio |
| 72 | Visio Professional 2019 Key (2 PC) | 2025.0 | visio |
| 73 | Visio Professional 2016 Key (2 PC) | 2250.0 | visio |
| 77 | SQL Server 2010/2013/2016/2019 Standard Retail Key (1 PC) | 9000.0 | server-sql |
| 78 | SQL Server 2022 standard Retail Key (1 PC) | 37500.0 | server-sql |
| 84 | Windows Server 2022 RDS 50 CAL | 6300.0 | server-sql |
| 85 | Windows Server 2019 RDS 50 CAL | 9000.0 | server-sql |
| 86 | Windows Server 2016 RDS 50 CAL | 9000.0 | server-sql |
| 87 | Windows Server 2012 R2 RDS 50 CAL | 9000.0 | server-sql |
| 88 | Windows Server 2012 RDS 50 CAL | 5583.0 | server-sql |
| 89 | Windows Server 2008 RDS 50 CAL | 5583.0 | server-sql |
| 90 | Google Drive without limits | 7714.0 | cloud-storage |
| 91 | Google Drive 10TB | 3724.0 | cloud-storage |
| 92 | Google Drive 2TB | 6000.0 | cloud-storage |
| 93 | Google Drive 100GB | 2400.0 | cloud-storage |
| 99 | Autodesk BIM Collaborate Pro 1 Year | 91530.0 | design-architecture-software |
| 100 | Autodesk PDMD Package 1 Year | 111870.0 | design-architecture-software |
| 101 | Autodesk AEC Package 1 Year | 122040.0 | design-architecture-software |
| 105 | Autodesk One Software Edu 1 Year | 3559.0 | design-architecture-software |
| 107 | Autodesk AEC edu Collection 1 Year | 17798.0 | design-architecture-software |
| 108 | Autodesk AEC Collection edu 3 Years | 30510.0 | design-architecture-software |
| 109 | Autodesk PDM Edu Collection 1 Year | 15255.0 | design-architecture-software |
| 110 | Autodesk PDM Edu Collection 3 Year | 30510.0 | design-architecture-software |
| 112 | Autodesk All 40 apps Edu 3 Year | 35595.0 | design-architecture-software |
| 132 | Archicad version 22 Mac and PC 1 year | 15000.0 | design-architecture-software |
| 147 | Corona renderer account and password | 83754.0 | design-architecture-software |
| 148 | V-Ray account 1 year | 116325.0 | design-architecture-software |
| 149 | Sketchup pro 1 year subscription | 93060.0 | design-architecture-software |
| 150 | Sketchup studio with Vray 1 year | 102366.0 | design-architecture-software |
| 151 | Enscape 1 year account | 93060.0 | design-architecture-software |
| 152 | Rhino 8 lifetime user account | 325710.0 | design-architecture-software |
| 133 | Adobe creative cloud admin panel 500 users | 138000.0 | adobe-products |
| 135 | Adobe ONE Software 1 Year enterprise | 30244.0 | adobe-products |
| 136 | Adobe Photoshop Elements 2023 win/mac Lifelong | 32571.0 | adobe-products |
| 137 | Adobe Premiere Elements 2023 win/mac Lifelong | 32571.0 | adobe-products |
| 138 | Adobe Premiere Elements 2021 win/mac Lifelong | 27918.0 | adobe-products |
| 139 | Adobe Acrobat Pro DC 2017 Lifetime Windows | 69795.0 | adobe-products |
| 142 | CorelDRAW Graphic/Technical suite 2021 Windows | 37224.0 | coreldraw |
| 143 | CorelDRAW Graphic/Technical suite 2022 PC/Mac | 55836.0 | coreldraw |
| 144 | CorelDRAW 2023 graphic suit key PC/MAC | 93060.0 | coreldraw |
| 145 | CorelDRAW 2024 graphic suit key PC/MAC | 120978.0 | coreldraw |
| 120 | Youtube premium 1 year in user ID | 3200.0 | streaming-subscriptions |
| 121 | Netflix Premium 5 Screens 3 Months | 4200.0 | streaming-subscriptions |
| 122 | Netflix Premium 5 Screens 6 Months | 8000.0 | streaming-subscriptions |

_…and 49 more (see CSV)._

## Next step

Reply to approve applying MATCHED price updates and creating NEW products.
AMBIGUOUS rows stay untouched until you resolve them.
