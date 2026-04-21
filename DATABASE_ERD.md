# Entity Relationship Diagram (ERD)
## Crop Disease Detection System

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          DATABASE SCHEMA                                     │
└─────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────┐
│         User             │
├──────────────────────────┤
│ PK  id (INTEGER)         │
│     username (STRING)    │◄────┐
│     password_hash (STR)  │     │
│     created_at (DATETIME)│     │
└──────────────────────────┘     │
                                 │ Created By
                                 │
┌──────────────────────────┐     │
│       Dataset            │     │
├──────────────────────────┤     │
│ PK  id (INTEGER)         │─────┘
│     name (STRING)        │
│     description (TEXT)   │
│     created_at (DATETIME)│
│     status (STRING)      │         ┌─────────────────────────┐
│     image_count (INT)    │         │   Status Values:        │
│     classes (TEXT/JSON)  │         │   - uploaded            │
│     file_path (STRING)   │         │   - processing          │
└──────────────────────────┘         │   - ready               │
         │                            └─────────────────────────┘
         │ 1
         │
         │ Used By
         │
         │ N
         ▼
┌──────────────────────────┐
│     TrainingJob          │
├──────────────────────────┤
│ PK  id (INTEGER)         │
│ FK  dataset_id (INT)     │
│     job_id (STRING/UUID) │
│     model_name (STRING)  │
│     status (STRING)      │         ┌─────────────────────────┐
│     progress (INTEGER)   │         │   Status Values:        │
│     accuracy (FLOAT)     │         │   - queued              │
│     loss (FLOAT)         │         │   - training            │
│     created_at (DATETIME)│         │   - completed           │
│     completed_at (DTIME) │         │   - failed              │
│     model_path (STRING)  │         └─────────────────────────┘
│     tflite_path (STRING) │
│     labels_path (STRING) │
│     log_file (STRING)    │
└──────────────────────────┘
         │ 1
         │
         │ Produces
         │
         │ N
         ▼
┌──────────────────────────┐
│     ModelVersion         │
├──────────────────────────┤
│ PK  id (INTEGER)         │
│ FK  training_job_id (INT)│
│     version (STRING)     │
│     is_active (BOOLEAN)  │
│     created_at (DATETIME)│
│     download_count (INT) │
│     accuracy (FLOAT)     │
│     model_size_mb (FLOAT)│
└──────────────────────────┘


┌──────────────────────────────┐
│  TreatmentRecommendation     │
├──────────────────────────────┤
│ PK  id (INTEGER)             │
│     disease_name (STRING)    │  ◄── UNIQUE
│     crop_type (STRING)       │
│     treatment (TEXT)         │
│     created_at (DATETIME)    │
│     updated_at (DATETIME)    │
└──────────────────────────────┘


═══════════════════════════════════════════════════════════════════════════════
                              RELATIONSHIPS
═══════════════════════════════════════════════════════════════════════════════

1. User → Dataset (1:N)
   - One user can create multiple datasets
   - Implicit relationship (no FK in current schema)

2. Dataset → TrainingJob (1:N)
   - One dataset can be used for multiple training jobs
   - FK: training_job.dataset_id → dataset.id

3. TrainingJob → ModelVersion (1:N)
   - One training job produces one or more model versions
   - FK: model_version.training_job_id → training_job.id

4. TreatmentRecommendation (Independent)
   - Standalone table
   - Linked to diseases by disease_name (logical relationship)
   - No foreign keys


═══════════════════════════════════════════════════════════════════════════════
                            DATA FLOW DIAGRAM
═══════════════════════════════════════════════════════════════════════════════

┌─────────────┐
│   Upload    │
│   Dataset   │
└──────┬──────┘
       │
       ▼
┌─────────────┐      ┌──────────────┐
│   Extract   │─────►│   Dataset    │
│   & Store   │      │   Record     │
└─────────────┘      └──────┬───────┘
                            │
                            ▼
                     ┌──────────────┐
                     │   Start      │
                     │   Training   │
                     └──────┬───────┘
                            │
                            ▼
                     ┌──────────────┐      ┌──────────────┐
                     │  Training    │─────►│   Model      │
                     │  Job         │      │   Version    │
                     └──────────────┘      └──────┬───────┘
                                                  │
                                                  ▼
                                           ┌──────────────┐
                                           │   Activate   │
                                           │   Model      │
                                           └──────┬───────┘
                                                  │
                                                  ▼
                                           ┌──────────────┐
                                           │   Android    │
                                           │   Download   │
                                           └──────────────┘


═══════════════════════════════════════════════════════════════════════════════
                          ANDROID APP DATA FLOW
═══════════════════════════════════════════════════════════════════════════════

┌─────────────────┐
│  Check Updates  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────────┐
│  Download Model │─────►│  Download Labels │
└─────────────────┘      └────────┬─────────┘
                                  │
                                  ▼
                         ┌──────────────────┐
                         │ Download         │
                         │ Treatments       │
                         └────────┬─────────┘
                                  │
                                  ▼
                         ┌──────────────────┐
                         │  Store Locally   │
                         │  (Offline Cache) │
                         └────────┬─────────┘
                                  │
                                  ▼
                         ┌──────────────────┐
                         │  Scan & Detect   │
                         │  Disease         │
                         └────────┬─────────┘
                                  │
                                  ▼
                         ┌──────────────────┐
                         │  Show Treatment  │
                         │  Recommendation  │
                         └──────────────────┘


═══════════════════════════════════════════════════════════════════════════════
                            TABLE DETAILS
═══════════════════════════════════════════════════════════════════════════════

User Table:
- Stores admin credentials
- Password hashed with werkzeug.security
- Default user: admin/admin123

Dataset Table:
- Stores uploaded dataset information
- classes: JSON array of disease class names
- file_path: Location of extracted images
- status: Tracks processing state

TrainingJob Table:
- Tracks model training progress
- job_id: UUID for unique identification
- progress: 0-100 percentage
- Stores paths to generated model files

ModelVersion Table:
- Represents deployable model versions
- is_active: Only one can be active at a time
- download_count: Tracks Android app downloads
- Linked to training job that created it

TreatmentRecommendation Table:
- Stores disease treatment information
- disease_name: Must be unique
- treatment: Full text treatment instructions
- Downloaded by Android app for offline use


═══════════════════════════════════════════════════════════════════════════════
                          KEY CONSTRAINTS
═══════════════════════════════════════════════════════════════════════════════

Primary Keys:
- All tables have auto-incrementing INTEGER primary keys

Unique Constraints:
- user.username (UNIQUE)
- training_job.job_id (UNIQUE)
- treatment_recommendation.disease_name (UNIQUE)

Foreign Keys:
- training_job.dataset_id → dataset.id
- model_version.training_job_id → training_job.id

Indexes (Recommended):
- dataset.status
- training_job.status
- model_version.is_active
- treatment_recommendation.disease_name
```

## Summary

This database schema supports:
1. **User Management**: Admin authentication
2. **Dataset Management**: Upload and organize training data
3. **Training Pipeline**: Track model training jobs
4. **Model Versioning**: Manage multiple model versions
5. **Treatment System**: Store and distribute disease treatments
6. **Android Integration**: API for model and treatment downloads

The design is simple, efficient, and supports offline functionality for the Android app.


═══════════════════════════════════════════════════════════════════════════════
                        USER ROLES & ACCESS CONTROL
═══════════════════════════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────────────────────┐
│                          ADMIN PANEL (Web Interface)                         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────────────────┐                                               │
│  │         User             │  ◄── ADMIN AUTHENTICATION ONLY                │
│  ├──────────────────────────┤                                               │
│  │ PK  id (INTEGER)         │                                               │
│  │     username (STRING)    │      Default Credentials:                     │
│  │     password_hash (STR)  │      • Username: admin                        │
│  │     created_at (DATETIME)│      • Password: admin123                     │
│  └──────────────────────────┘                                               │
│                                                                              │
│  Access Rights:                                                              │
│  ✓ Upload datasets                                                           │
│  ✓ Start/stop training                                                       │
│  ✓ Manage model versions                                                     │
│  ✓ Add/edit/delete treatments                                                │
│  ✓ View statistics                                                           │
│  ✓ Export database                                                           │
│                                                                              │
│  URL: http://localhost:5000                                                  │
│  Authentication: Required (session-based)                                    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│                        ANDROID APP (Mobile Application)                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  NO USER TABLE - NO AUTHENTICATION REQUIRED                                  │
│                                                                              │
│  Access Rights:                                                              │
│  ✓ Download models (public API)                                             │
│  ✓ Download labels (public API)                                             │
│  ✓ Download treatments (public API)                                         │
│  ✓ Scan images locally                                                       │
│  ✓ View detection results                                                    │
│  ✓ View treatment recommendations                                            │
│                                                                              │
│  API Endpoints (No Auth):                                                    │
│  • GET  /api/android/check-updates                                           │
│  • GET  /api/android/download-model/{id}                                     │
│  • GET  /api/android/download-labels/{id}                                    │
│  • GET  /api/android/download-treatments                                     │
│                                                                              │
│  Data Storage: Local device only (offline-first)                             │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════════════
                          AUTHENTICATION FLOW
═══════════════════════════════════════════════════════════════════════════════

ADMIN PANEL LOGIN:
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │
       │ 1. Navigate to http://localhost:5000
       ▼
┌─────────────┐
│ Login Page  │
└──────┬──────┘
       │
       │ 2. Enter credentials (admin/admin123)
       ▼
┌─────────────┐      ┌──────────────┐
│   Verify    │─────►│  User Table  │
│ Credentials │      │  Lookup      │
└──────┬──────┘      └──────────────┘
       │
       │ 3. Create session
       ▼
┌─────────────┐
│  Dashboard  │
│  (Logged In)│
└─────────────┘


ANDROID APP (NO LOGIN):
┌─────────────┐
│ Android App │
└──────┬──────┘
       │
       │ 1. Open app (no login required)
       ▼
┌─────────────┐
│  Main Menu  │
└──────┬──────┘
       │
       │ 2. Direct access to features
       ▼
┌─────────────┐      ┌──────────────┐
│   Scan or   │─────►│  Public API  │
│   Settings  │      │  (No Auth)   │
└─────────────┘      └──────────────┘


═══════════════════════════════════════════════════════════════════════════════
                    SECURITY & ACCESS COMPARISON
═══════════════════════════════════════════════════════════════════════════════

┌────────────────────┬──────────────────────┬──────────────────────┐
│     Feature        │    Admin Panel       │    Android App       │
├────────────────────┼──────────────────────┼──────────────────────┤
│ Authentication     │ ✓ Required           │ ✗ Not required       │
│ User Table         │ ✓ Used               │ ✗ Not used           │
│ Session Management │ ✓ Flask sessions     │ ✗ None               │
│ Password Storage   │ ✓ Hashed (werkzeug)  │ ✗ N/A                │
│ Upload Datasets    │ ✓ Allowed            │ ✗ Not allowed        │
│ Train Models       │ ✓ Allowed            │ ✗ Not allowed        │
│ Manage Treatments  │ ✓ Allowed            │ ✗ Not allowed        │
│ Download Models    │ ✓ Allowed            │ ✓ Allowed (public)   │
│ Scan Images        │ ✗ Not available      │ ✓ Allowed            │
│ View Treatments    │ ✓ Allowed            │ ✓ Allowed            │
│ Offline Mode       │ ✗ Requires server    │ ✓ Fully supported    │
└────────────────────┴──────────────────────┴──────────────────────┘


═══════════════════════════════════════════════════════════════════════════════
                          NOTES ON USER TABLE
═══════════════════════════════════════════════════════════════════════════════

Purpose:
- The User table is ONLY for admin panel authentication
- It is NOT used by the Android app
- It is NOT for end-users (farmers/agricultural workers)

Current Implementation:
- Single admin user created on first run
- Username: admin
- Password: admin123 (should be changed in production)
- Password hashed using werkzeug.security.generate_password_hash

Security Considerations:
- Admin panel should only be accessible on local network
- Change default password immediately
- Consider adding role-based access control (RBAC) for multiple admins
- Android API endpoints are intentionally public (no auth) for ease of use

Future Enhancements (Optional):
- Add AppUser table for Android app user accounts
- Add ScanHistory table to track user scans
- Add UserFeedback table for treatment effectiveness
- Add role field to User table (admin, viewer, trainer)


═══════════════════════════════════════════════════════════════════════════════
                    OPTIONAL: ANDROID USER ACCOUNTS
═══════════════════════════════════════════════════════════════════════════════

If you want to add user accounts to the Android app, you would need:

┌──────────────────────────┐
│       AppUser            │  ◄── NEW TABLE (Optional)
├──────────────────────────┤
│ PK  id (INTEGER)         │
│     username (STRING)    │
│     email (STRING)       │
│     password_hash (STR)  │
│     phone (STRING)       │
│     location (STRING)    │
│     created_at (DATETIME)│
└──────────────────────────┘
         │ 1
         │
         │ Has Many
         │
         │ N
         ▼
┌──────────────────────────┐
│     ScanHistory          │  ◄── NEW TABLE (Optional)
├──────────────────────────┤
│ PK  id (INTEGER)         │
│ FK  app_user_id (INT)    │
│     disease_detected (STR)│
│     confidence (FLOAT)   │
│     image_path (STRING)  │
│     location (STRING)    │
│     scanned_at (DATETIME)│
│     treatment_viewed (BOOL)│
└──────────────────────────┘

Benefits of Android User Accounts:
✓ Track scan history per user
✓ Personalized recommendations
✓ Location-based disease tracking
✓ Treatment effectiveness feedback
✓ User analytics and insights

Drawbacks:
✗ Requires internet for login
✗ More complex app architecture
✗ Privacy concerns with data collection
✗ Requires user registration flow

Current Design Decision:
- NO user accounts in Android app
- Prioritizes offline functionality
- Simpler user experience
- No data collection or privacy concerns
