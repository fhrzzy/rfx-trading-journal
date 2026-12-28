# Investor-password connector implementation plan

## User experience

The user should only need the RFX Android APK. The account-link form will ask for:
- Broker: initially HFM
- MT5 server: exact server name shown in the MT5 login screen
- Account login number
- Investor password (read-only)

The app must warn users not to enter their master trading password. Passwords must be sent only over HTTPS and must never be written to app logs, analytics, crash reports, or ordinary local preferences.

## Connector choices

### A. Server-side MT5 terminal (preferred general-purpose prototype)

Run a supported MT5 terminal on a server and log in using the investor password. A local adapter reads account history and state through a supported terminal integration. This removes the user's personal PC and does not require an EA on the user's account, but it still requires an always-on compatible server runtime. Python's MetaTrader5 package is coupled to a running terminal and is not a pure cloud REST API.

### B. Official broker data API

Use only if HFM confirms an official, documented, authorized read-only API for retail account history. Do not infer availability from the existence of an investor password.

### C. Third-party hosted MT5 API

Evaluate only if its pricing, privacy terms, retention, read-only permissions, HFM server support, and cancellation terms are clear. A paid/trial API cannot be silently used in the free RFX product.

## HFM validation checklist

1. Obtain an HFM demo MT5 account.
2. Identify the exact server string shown by MT5.
3. Set or retrieve the investor password using HFM-supported account tools.
4. Confirm the investor login succeeds in the official MT5 client.
5. Test whether the chosen server-side adapter can authenticate to that exact HFM server.
6. Import a bounded history window and compare deal tickets, symbol, side, volume, price, commission, swap, and net P/L with MT5.
7. Confirm that all trade operations are unavailable and that no master password is requested.
8. Test invalid credentials, reconnects, overlapping history windows, and credential deletion.

## Hosting gate

Before promising automatic 24/7 sync, verify that a free host:
- permits a persistent process and required terminal runtime;
- supports the required OS/architecture and MT5 terminal;
- does not sleep or terminate the process;
- provides persistent encrypted storage or a secure secret store;
- does not require a payment method or automatically convert a trial to paid service;
- has adequate data transfer and uptime for the intended account count.

If no host passes these checks, ship the local journal and manual MT5 statement import as the zero-cost mode. Do not fake an online status.
