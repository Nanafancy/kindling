<div align="center">

# 🔥 Kindling

**Gasless onboarding for the Stellar ecosystem.**
Cover a new user's first fees and reserves, under rules enforced on-chain.

[![Built on Stellar](https://img.shields.io/badge/built%20on-Stellar-000000?logo=stellar)](https://stellar.org)
[![Soroban](https://img.shields.io/badge/contracts-Soroban%20%7C%20Rust-orange)](https://soroban.stellar.org)
[![Express](https://img.shields.io/badge/api-Express-000000?logo=express)](https://expressjs.com)
[![React](https://img.shields.io/badge/web-React-61DAFB?logo=react)](https://react.dev)
[![Dart](https://img.shields.io/badge/sdk-Dart%20%7C%20Flutter-0175C2?logo=dart)](https://dart.dev)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

---

## What is Kindling?

Every fire needs a spark. On Stellar, a brand-new user has to hold XLM before
they can sign a single transaction, and for people in emerging markets that
first step is often where they give up.

**Kindling** is an open-source sponsorship layer. Apps, DAOs and foundations
create **sponsorship campaigns** that pay network fees (and, where allowed,
account reserves) on behalf of users. Campaign rules live in Soroban contracts,
so sponsors know exactly what they are paying for and users know exactly what
is covered.

## Why Stellar?

- **Fee-bump transactions** let a sponsor pay fees without touching the user's key.
- **Sponsored reserves** allow accounts and trustlines to be created without the user holding XLM.
- **Soroban** gives us transparent, auditable budgets and policy checks.
- Low fees mean a sponsor can onboard thousands of users for a small budget.

## How it works

1. A **sponsor** creates a campaign and deposits a budget into the vault.
2. The sponsor sets **policies**: per-user cap, daily limit, allowed contracts and operations, expiry.
3. A **user** builds and signs a transaction in the dapp. Their key never leaves their wallet.
4. The **relayer** checks the campaign policy on-chain, wraps the transaction in a fee-bump, and submits it.
5. Usage is **recorded on-chain** and the sponsor sees it live in the dashboard.

The relayer can draw funds only within an on-chain allowance, and the sponsor
can revoke it at any time.

## Features

- 🏦 **Sponsor vault**: deposit USDC or XLM budgets per campaign, withdraw unused funds any time.
- 📜 **On-chain policies**: per-user and daily caps, contract and operation allowlists, start and expiry times.
- 🔑 **Relayer allowance**: a capped, revocable on-chain limit on how much the relayer can spend.
- 🎟️ **Eligibility rules**: first-transaction-only, attested wallets only, or an allowlist.
- 🧾 **Usage ledger**: every sponsored transaction is recorded for transparent accounting.
- 🛡️ **Abuse controls**: rate limits, per-IP and per-wallet throttles, and a campaign pause switch.
- 📊 **Sponsor dashboard**: spend, remaining budget, top users and failure reasons.
- 📱 **Dart / Flutter SDK**: add gasless transactions to a mobile app in a few lines.
- 🧪 **Dry-run mode**: simulate a transaction against a campaign without spending anything.
- 🔐 **SEP-10 auth** for sponsors and API keys for integrating apps.

## Architecture

```mermaid
flowchart LR
    U[User] --> M[Flutter App + Kindling Dart SDK]
    U --> D[Web Dapp]
    M -->|signed tx| API[Express Relayer API]
    D -->|signed tx| API
    API -->|check policy| C[(Kindling Contracts - Rust/Soroban)]
    API -->|fee-bump tx| N[Stellar Network]
    API -->|record usage| C
    S[Sponsor] --> W[React Dashboard]
    W -->|fund / set policy| C
    W -->|REST| API
    API --> DB[(PostgreSQL)]
```

## Repository layout

```
kindling/
├── contracts/               # Rust / Soroban workspace
│   ├── sponsor-vault/       # Budgets, deposits, withdrawals
│   ├── policy-registry/     # Caps, allowlists, expiry, eligibility
│   └── usage-ledger/        # Per-user and per-campaign accounting
├── backend/                 # Express + TypeScript service
│   ├── src/
│   │   ├── routes/          # campaigns, sponsor, usage, auth
│   │   ├── relayer/         # Policy check, fee-bump builder, submitter
│   │   ├── services/        # Abuse controls, dry-run simulator
│   │   ├── middleware/      # Auth, rate limiting, validation (zod)
│   │   └── db/              # Prisma schema and migrations
│   └── tests/
├── frontend/                # React + Vite + TypeScript
│   └── src/
│       ├── pages/           # Campaigns, Campaign detail, Usage, Demo
│       ├── components/
│       └── hooks/           # useWallet, useCampaign, useSponsoredTx
├── sdk-dart/                # Dart / Flutter client SDK
│   ├── lib/                 # KindlingClient, quote, sponsored submit
│   ├── example/             # Flutter demo app
│   └── test/
├── docs/                    # Design notes, threat model, integration guide
├── docker-compose.yml
└── README.md
```

## Smart contract interface (summary)

```rust
// sponsor-vault
fn create_campaign(env, sponsor, token, budget, policy_id) -> u64;
fn top_up(env, campaign_id, amount);
fn withdraw_unused(env, campaign_id);               // sponsor only
fn set_relayer_allowance(env, campaign_id, relayer, max_per_epoch);
fn draw(env, campaign_id, relayer, amount);         // relayer, within allowance

// policy-registry
fn set_policy(env, campaign_id, policy);            // caps, allowlists, expiry
fn check(env, campaign_id, user, contract, op, fee) -> bool;

// usage-ledger
fn record(env, campaign_id, user, fee_paid);        // relayer only
fn usage_of(env, campaign_id, user) -> UsageStats;
```

## Dart SDK example

```dart
final kindling = KindlingClient(
  apiUrl: 'https://api.example.com',
  apiKey: 'YOUR_API_KEY',
);

// Ask if this transaction would be sponsored
final quote = await kindling.quote(campaignId: 1, signedXdr: xdr);

if (quote.sponsored) {
  final result = await kindling.submit(campaignId: 1, signedXdr: xdr);
  print('Confirmed: ${result.hash}');
}

kindling.close();
```

The SDK sends `Authorization: Bearer <apiKey>` and JSON requests to
`POST /sponsor/quote` and `POST /sponsor/submit`, with `campaignId` and
`signedXdr` fields. Quote responses include a boolean `sponsored` field;
successful submit responses include the transaction `hash`. Call `close()` when
the client is no longer needed.

Run the SDK unit tests with:

```bash
cd sdk-dart
dart pub get
dart test
```

## Backend API (summary)

| Method | Endpoint                          | Description                                   |
| ------ | --------------------------------- | --------------------------------------------- |
| POST   | `/auth/challenge`, `/auth/verify` | SEP-10 sponsor login                          |
| GET    | `/campaigns`                      | List a sponsor's campaigns                    |
| GET    | `/campaigns/:id`                  | Budget, policy and status                     |
| POST   | `/sponsor/quote`                  | Check if a transaction would be sponsored     |
| POST   | `/sponsor/submit`                 | Fee-bump and submit a user-signed transaction |
| GET    | `/campaigns/:id/usage`            | Spend, per-user stats, failure reasons        |
| POST   | `/campaigns/:id/pause`            | Pause or resume a campaign                    |

API docs are served at `http://localhost:4000/docs` (OpenAPI).

## Quick start

**Prerequisites:** Rust + `stellar-cli`, Node 20+, Docker, Flutter (for the SDK example).

```bash
# 1. Clone
git clone https://github.com/kindling-labs/kindling.git && cd kindling

# 2. Build and test contracts
cd contracts && cargo test && stellar contract build && cd ..

# 3. Deploy to testnet
stellar keys generate deployer --network testnet --fund
./scripts/deploy-testnet.sh

# 4. Start backend and database
cp backend/.env.example backend/.env
docker compose up -d db
cd backend && npm install && npx prisma migrate dev && npm run dev

# 5. Start frontend
cd ../frontend && npm install && npm run dev

# 6. (Optional) Run the Flutter demo
cd ../sdk-dart/example
flutter create --platforms=android,ios,web .
flutter pub get
flutter run
```

## Roadmap

- [x] Sponsor vault and policy contracts
- [ ] Usage ledger and relayer allowance
- [ ] Express relayer with fee-bump submission
- [ ] React sponsor dashboard
- [x] Dart / Flutter SDK
- [ ] Sponsored reserves for account and trustline creation
- [ ] Attestation-based eligibility
- [ ] TypeScript SDK for web dapps
- [ ] Multi-relayer support and key rotation

## Contributing

Kindling is built for the community. Check the
[`good first issue`](../../labels/good%20first%20issue) label, read
[CONTRIBUTING.md](CONTRIBUTING.md), and join the conversation in
[GitHub Discussions](../../discussions). Contracts, API, UI, Dart SDK, docs and
testing contributions are all welcome.

## Security

Contracts are **unaudited** and for testnet use only. Please report
vulnerabilities privately via [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).

<div align="center">
<sub>Light the first spark. 🔥</sub>
</div>
