# ExpenseApp Technical Documentation

**Documentation target:** `Milestone 06/Manager Only, Obviously`  
**Documented release:** repository snapshot supplied for Challenge #10  
**Prepared by:** Manus AI

## Scope and implementation status

This document describes the actual `ExpenseApp` application contained in `Milestone 06/Manager Only, Obviously`. It is an Express and MongoDB backend with Mongoose models and a React/Vite frontend scaffold in the wider repository context. The selected application is primarily an API challenge: its checked-in directory contains the backend service, models, controllers, middleware, and route modules, but it does not contain a separate frontend directory or a deployed production URL. The deployment instructions below therefore distinguish the verified local setup from a future hosted deployment rather than inventing a live URL.

## 1. System Architecture

ExpenseApp is a role-aware expense-management API. A client sends JSON requests over HTTP to the Express server. The server mounts authentication routes under `/api/auth`, expense routes under `/api/expenses`, and user routes under `/api/users`. Protected routes pass through JWT authentication middleware, which reads a `Bearer` token, verifies it with `JWT_SECRET`, loads the corresponding user from MongoDB, and attaches the user to `req.user`.

The backend connects to MongoDB through Mongoose using the `MONGO_URI` environment variable. Mongoose models define the `User` and `Expense` collections. Controllers translate validated request intent into database reads and writes, and JSON responses are returned to the client. The browser or API client never connects directly to MongoDB; all persistence operations pass through the Express service.

```text
API client / React client
        │  JSON over HTTP; Authorization: Bearer <JWT>
        ▼
Express application (server.js, default port 3000)
        ├── /api/auth       → authController.js
        ├── /api/expenses   → expenseController.js + protect middleware
        └── /api/users      → userController.js + protect middleware
        │
        ▼
JWT verification and current-user lookup
        │
        ▼
Mongoose ODM
        │  MONGO_URI
        ▼
MongoDB database
        ├── users
        └── expenses (submittedBy → users._id)
```

At startup, `server.js` loads environment variables, calls `connectDB()`, starts Express, and seeds three users plus three example expenses when the database is empty. Passwords are hashed by the `User` model's `pre('save')` hook using `bcryptjs`. Login and signup issue JWTs with a seven-day expiry. The checked-in code has no external API integration and no verified hosted frontend or backend URL.

## 2. API Documentation

All paths below are relative to the server origin, for example `http://localhost:3000`. Protected endpoints require the header `Authorization: Bearer <token>` returned by login or signup. The route contracts are derived from `routes/*.js` and `controllers/*.js` in the selected application.

### Authentication endpoints

| Method and route | Authentication | Request body | Successful response | Status codes |
|---|---|---|---|---|
| `POST /api/auth/login` | Public | `{ "email": string, "password": string }` | `{ "_id": string, "name": string, "email": string, "role": "user"\|"manager"\|"admin", "token": string }` | `200` success; `401` invalid credentials |
| `POST /api/auth/signup` | Public | `{ "name": string, "email": string, "password": string }` | `201` with the created user's `_id`, `name`, `email`, `role`, and seven-day JWT `token` | `201` created; `400` duplicate email or invalid user data |

### Expense endpoints

| Method and route | Authentication | Request body | Successful response | Status codes |
|---|---|---|---|---|
| `GET /api/expenses` | Bearer JWT | None | JSON array of all expenses; `submittedBy` is populated with `name` and `email` | `200` JSON array; `401` missing or invalid token |
| `GET /api/expenses/mine` | Bearer JWT | None | JSON array containing expenses whose `submittedBy` equals the authenticated user's ID | `200` JSON array; `401` missing or invalid token |
| `POST /api/expenses` | Bearer JWT | `{ "title": string, "amount": number, "category": "travel"\|"meals"\|"supplies"\|"other" }` | `201` with the created expense, including default `status: "pending"`, `submittedBy`, and `createdAt` | `201` created; `401` missing or invalid token; Mongoose validation errors may produce an unhandled error response |
| `PUT /api/expenses/:id` | Bearer JWT | Any update fields accepted by the Mongoose model, commonly `title`, `amount`, `category`, or `status` | `200` with the updated expense document | `200` updated; `401` missing or invalid token; a missing document may serialize as `null` |
| `PUT /api/expenses/:id/approve` | Bearer JWT | None | `200` with the expense after setting `status` to `"approved"` | `200` updated; `401` missing or invalid token; a missing document may serialize as `null` |
| `PUT /api/expenses/:id/reject` | Bearer JWT | None | `200` with the expense after setting `status` to `"rejected"` | `200` updated; `401` missing or invalid token; a missing document may serialize as `null` |
| `DELETE /api/expenses/:id` | Bearer JWT | None | `{ "message": "Expense removed" }` | `200` deleted; `401` missing or invalid token |

### User endpoints

| Method and route | Authentication | Request body | Successful response | Status codes |
|---|---|---|---|---|
| `GET /api/users` | Bearer JWT | None | JSON array of users with passwords excluded | `200` JSON array; `401` missing or invalid token |
| `PUT /api/users/:id/role` | Bearer JWT | `{ "role": "user"\|"manager"\|"admin" }` | `{ "_id": string, "name": string, "email": string, "role": string }` | `200` updated; `401` missing or invalid token; `404` user not found |
| `GET /api/users/me` | Bearer JWT | None | Current user document with password excluded | `200` user object; `401` missing or invalid token; `404` user not found |

### Authorization behavior documented from the supplied snapshot

The supplied application calls `protect` on every non-public route, but the route files mark several stronger role requirements as intended rather than implemented. In particular, the snapshot does not yet enforce manager/admin access on all-expenses and approve/reject routes, admin-only access on user administration and delete routes, or ownership checks on expense updates. This is documented explicitly because technical documentation must describe the code that exists, not claim controls that are absent.

## 3. Database Design

The application uses MongoDB through Mongoose. The database name is determined by the connection string supplied in `MONGO_URI`; the code does not hard-code a database name.

### User collection

| Field | Mongoose type | Constraints and behavior |
|---|---|---|
| `_id` | `ObjectId` | Automatically generated primary key |
| `name` | `String` | Required |
| `email` | `String` | Required and unique |
| `password` | `String` | Required; hashed with `bcryptjs` before save |
| `role` | `String` | Enum: `user`, `manager`, or `admin`; defaults to `user` |

### Expense collection

| Field | Mongoose type | Constraints and behavior |
|---|---|---|
| `_id` | `ObjectId` | Automatically generated primary key |
| `title` | `String` | Required |
| `amount` | `Number` | Required |
| `category` | `String` | Required enum: `travel`, `meals`, `supplies`, or `other` |
| `status` | `String` | Enum: `pending`, `approved`, or `rejected`; defaults to `pending` |
| `submittedBy` | `ObjectId` | Required reference to the `User` model |
| `createdAt` | `Date` | Defaults to the current date and time |

> **Relationship:** One user can submit many expenses. Each expense has exactly one required `submittedBy` reference to `users._id`. The `GET /api/expenses` controller populates this reference with the submitter's `name` and `email`.

## 4. Deployment Documentation

### Local setup

1. Install Node.js 18 or newer and ensure MongoDB is available through a local instance or a hosted MongoDB provider.
2. Clone the repository and enter the selected application directory:

```bash
git clone <published-repository-url>
cd "Project-Engineering-main/Milestone 06/Manager Only, Obviously"
```

3. Install dependencies:

```bash
npm install
```

4. Create a `.env` file from the committed template:

```bash
cp .env.example .env
```

5. Set the environment variables below. Never commit the populated `.env` file.

| Variable | Required | Description | Example |
|---|---:|---|---|
| `MONGO_URI` | Yes | MongoDB connection string used by `mongoose.connect()` | `mongodb://127.0.0.1:27017/expenseapp` |
| `JWT_SECRET` | Yes | Long random secret used to sign and verify seven-day JWTs | `replace-with-a-long-random-secret` |
| `PORT` | No | HTTP port; the application defaults to `3000` | `3000` |

6. Start the API:

```bash
npm start
```

The server listens at `http://localhost:3000`. The root health response is `GET /`, which returns `ExpenseApp API is running...`. On the first successful database connection, the server seeds the three documented users and three sample expenses.

### Seeded local accounts

| Account | Role | Password | Intended use |
|---|---|---|---|
| `admin@expenseapp.io` | `admin` | `admin123` | Administration testing |
| `manager@expenseapp.io` | `manager` | `manager123` | Approval workflow testing |
| `user@expenseapp.io` | `user` | `user123` | Employee workflow and authorization testing |

These credentials are development fixtures from `server.js`; they must be replaced or removed before any real deployment.

### Deployment status and production checklist

No deployed URL or frontend application is present in the supplied repository snapshot. A production deployment therefore cannot be truthfully identified from the codebase. To deploy, provision a MongoDB database, set `MONGO_URI`, `JWT_SECRET`, and `PORT` in the hosting provider's secret configuration, run `npm install`, and use `npm start` as the start command. Restrict the database network access, replace seeded credentials, configure HTTPS, add request validation and role middleware, and set a production-grade error logger before exposing the API publicly.

## 5. Codebase Structure

```text
Milestone 06/Manager Only, Obviously/
├── .env.example                 ← Required environment-variable template
├── package.json                 ← Node package metadata and npm start script
├── server.js                    ← Express entry point, route mounting, and seed routine
├── config/
│   └── db.js                    ← Mongoose connection helper using MONGO_URI
├── controllers/
│   ├── authController.js        ← Login and signup handlers; JWT creation
│   ├── expenseController.js     ← Expense list, create, update, approval, rejection, deletion
│   └── userController.js        ← User list, role update, and current-profile handlers
├── middleware/
│   └── authMiddleware.js        ← Bearer-token extraction, JWT verification, and req.user loading
├── models/
│   ├── Expense.js               ← Expense Mongoose schema and User reference
│   └── User.js                  ← User schema, password hashing, and password comparison
├── routes/
│   ├── authRoutes.js            ← Public authentication routes
│   ├── expenseRoutes.js         ← Protected expense routes
│   └── userRoutes.js            ← Protected user routes
└── README.md                    ← Challenge-specific overview and setup notes
```

## Verification notes

The documentation was cross-checked against the selected application's `server.js`, `config/db.js`, `models/User.js`, `models/Expense.js`, `middleware/authMiddleware.js`, `controllers/*.js`, and `routes/*.js`. No placeholder endpoint, fictional collection, external API, or unverified live URL has been added.

## References

[1]: ../Milestone%2006/Manager%20Only,%20Obviously/server.js "ExpenseApp server entry point"
[2]: ../Milestone%2006/Manager%20Only,%20Obviously/routes/authRoutes.js "Authentication routes"
[3]: ../Milestone%2006/Manager%20Only,%20Obviously/routes/expenseRoutes.js "Expense routes"
[4]: ../Milestone%2006/Manager%20Only,%20Obviously/routes/userRoutes.js "User routes"
[5]: ../Milestone%2006/Manager%20Only,%20Obviously/controllers/authController.js "Authentication controllers"
[6]: ../Milestone%2006/Manager%20Only,%20Obviously/controllers/expenseController.js "Expense controllers"
[7]: ../Milestone%2006/Manager%20Only,%20Obviously/controllers/userController.js "User controllers"
[8]: ../Milestone%2006/Manager%20Only,%20Obviously/models/User.js "User schema"
[9]: ../Milestone%2006/Manager%20Only,%20Obviously/models/Expense.js "Expense schema"
[10]: ../Milestone%2006/Manager%20Only,%20Obviously/middleware/authMiddleware.js "JWT protection middleware"
[11]: ../Milestone%2006/Manager%20Only,%20Obviously/config/db.js "MongoDB connection helper"
[12]: ../Milestone%2006/Manager%20Only,%20Obviously/README.md "Project setup and endpoint overview"

---

**Submission artifact:** `docs/expenseapp-technical-documentation.pdf`

**Repository note:** The PDF is generated from this source document so the submitted artifact and its editable source remain synchronized.
