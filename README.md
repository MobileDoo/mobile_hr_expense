# Mobile Expenses

![Odoo 17.0](https://img.shields.io/badge/Odoo-17.0-714B67) ![License LGPL-3](https://img.shields.io/badge/license-LGPL--3-blue) ![Version 17.0.1.0.0](https://img.shields.io/badge/version-17.0.1.0.0-informational)

> Expenses with receipt photos and expense report approval in the MobileDoo app.

Odoo 17 addon of [MobileDoo](https://github.com/MobileDoo) (`mobile_hr_expense`).

## Overview

Expenses in the MobileDoo app: photograph a receipt, fill the expense, send it for approval, and approve or refuse from the phone.
It works through the real `hr.expense` form and buttons, so company rules and custom fields apply.

## Features

- Create an expense from a receipt photo (attached through `attachment/add`) and complete it in the server-computed form.
- One-tap **Submit for approval** (`mobile:submit`).
- Approvers get a dedicated list and approve or refuse with Odoo's own buttons and wizards.
- Push to the employee when their expense is decided; approvers are notified through the activity push of the core.
- Management overview card `expense_to_approve`.

### Expense reports (Odoo 17)

On this release Odoo groups expenses into **expense reports** (`hr.expense.sheet`). The addon adds a second record service,
`expense_report`, so approvers work on reports (scope `to_approve`) and employees on their own (`mine`). *Submit for approval* merges
Odoo's two steps, *Create Report* and *Submit to Manager*, into one. Approve, refuse (through the wizard) and reset are the real
buttons of the report form.

## Requirements

| | |
|---|---|
| Odoo | 17.0 (Community or Enterprise) |
| Odoo modules | `hr_expense` |
| MobileDoo addons | [`mobile_connector`](https://github.com/MobileDoo/mobile_connector/tree/17.0) (same branch) |
| Client | the [MobileDoo](https://github.com/MobileDoo) app for Android and iPhone |

This branch targets **Odoo 17** only; use the branch of your Odoo version.

## Installation

```bash
git clone --branch 17.0 https://github.com/MobileDoo/mobile_hr_expense.git
git clone --branch 17.0 https://github.com/MobileDoo/mobile_connector.git
# add the cloned folders to addons_path in odoo.conf, then:
odoo -d <database> -i mobile_hr_expense --stop-after-init
```

The addon is the `mobile_hr_expense/` folder at the root of the repository, so the repository folder itself can go on `addons_path`.

`auto_install` is set: Odoo installs `mobile_hr_expense` by itself as soon as all its dependencies are installed, so putting the folders on `addons_path` and updating the Apps list is enough.

To upgrade after pulling a newer version: `odoo -d <database> -u mobile_hr_expense --stop-after-init`.

### Full installation guide

Step by step, from the modules to the phones: server configuration, rights, home screens per role, push notifications and an acceptance checklist. [Installation guide](https://mobiledoo.pages.dev/install/) ([PDF](https://mobiledoo.pages.dev/install/MobileDoo-00-Installation-Guide.pdf)), also in Vietnamese: [Hướng dẫn cài đặt](https://mobiledoo.pages.dev/install/vi/).

### User guide

How each person uses the app day to day, one chapter per role (employees, managers, salespeople, warehouse, drivers, field service, factory). For `mobile_hr_expense`, read chapter **3.1 Employees and 3.2 Managers and approvers**: [User guide](https://mobiledoo.pages.dev/guide/#s3-1) ([PDF](https://mobiledoo.pages.dev/guide/MobileDoo-User-Guide.pdf)), also in Vietnamese: [Hướng dẫn sử dụng](https://mobiledoo.pages.dev/guide/vi/) ([PDF](https://mobiledoo.pages.dev/guide/MobileDoo-Huong-dan-su-dung.pdf)).

### Video guides

Short videos of the web and the mobile app, with English and Vietnamese subtitles, in the YouTube playlist [MobileDoo User guide](https://www.youtube.com/watch?v=KxSjWSjO9VM&list=PLKy9BYKGzR5w).

## Get the app and the guides

| Android | iPhone | Video guides | User guide |
|---|---|---|---|
| ![QR code of MobileDoo on Google Play](mobile_hr_expense/static/description/google-play-qr.png) | ![QR code of MobileDoo on the App Store](mobile_hr_expense/static/description/app-store-qr.png) | ![QR code of the video guides on YouTube](mobile_hr_expense/static/description/youtube-qr.png) | ![QR code of the MobileDoo user guide](mobile_hr_expense/static/description/user-guide-qr.png) |
| [MobileDoo on Google Play](https://play.google.com/store/apps/details?id=com.mobiledoo&hl=en) | [MobileDoo on the App Store](https://apps.apple.com/app/id6825443302) | [Playlist on YouTube](https://www.youtube.com/watch?v=KxSjWSjO9VM&list=PLKy9BYKGzR5w) | [User guide](https://mobiledoo.pages.dev/guide/) |

Scan a code with the camera of the phone, or open its link.

Open the app, scan the QR code of *Settings › Mobile* in Odoo (or type the server address) and sign in with your Odoo account.

## How it works

| Piece | Technical detail |
|---|---|
| Record service | `expense` on `hr.expense`: scope `mine` (capability `submit`)  |
| Services | `mobile.expense.service`; extends `hr.expense`, `mobile.api`, `mobile.dashboard.service`, `mobile.record.service` |
| Routes | Generic: `/records/expense/{list,spec,onchange,save,action,name_search,attachment/add}` |

### Capabilities

| Capability | Granted when |
|---|---|
| `submit` | the user has a linked employee and may create `hr.expense` |
| `approve` | member of `hr_expense.group_hr_expense_team_approver` (also unlocks the management overview) |

## Security

No groups, ACLs or data are added. Visibility and rights are those of `hr.expense` for the signed-in user; the routes answer
`403 feature_denied` without the capability.

## Extending

Override `_mobile_buttons(record, buttons)` to hide or rename a button for mobile only (and `_mobile_run_button` for a
`type: "mobile"` button), `_mobile_new_context()` for defaults of a new expense, or add fields through `_mobile_extra_fields`.

## Contributing

Issues and pull requests are welcome. Open pull requests against the branch of the Odoo version you are fixing (this one is `17.0`) and
keep the change inside the `mobile_hr_expense/` folder.

These repositories are published from MobileDoo's development repository, which remains the source of truth. A merged pull request is
taken back there, and the branches of the other Odoo versions are updated by the maintainers, so a fix is usually welcome even if you can
only test it on one version. `README.md` and `LICENSE` are generated at each release; changes to them are not carried back.

## License

LGPL-3: see [LICENSE](LICENSE).
