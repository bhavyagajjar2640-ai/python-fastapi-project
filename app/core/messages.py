# App Metadata
APP_TITLE = "Mini E-commerce Backend"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Assessment project built with FastAPI and PostgreSQL."

# Database Configuration
TABLE_CATEGORIES = "categories"
TABLE_PRODUCTS = "products"
TABLE_USERS = "users"

# Router Config
TAG_AUTH = "Auth"
TAG_CATEGORIES = "Categories"
TAG_PRODUCTS = "Products"

# Sorting and Parameters
SORT_DESC = "desc"
SORT_ASC = "asc"
SORT_BY_CREATED_AT = "created_at"
SORT_BY_PRICE = "price"
SORT_PATTERN_FIELDS = "^(price|created_at)$"
SORT_PATTERN_ORDER = "^(asc|desc)$"

# Logging Templates
LOG_APP_START = "Application metadata created"
LOG_REQUEST_INCOMING = "Incoming request | method=%s path=%s query=%s client=%s"
LOG_REQUEST_COMPLETED = "Completed request | method=%s path=%s status=%s"
LOG_HTTP_EXCEPTION = "HTTP exception raised: status=%s detail=%s"
LOG_VALIDATION_FAILED = "Validation failed: %s"
LOG_DB_OP_FAILED = "Database operation failed"
LOG_UNHANDLED_EXCEPTION = "Unhandled application exception"
LOG_LOGIN_ATTEMPT = "Login attempt | email=%s password=%s"

LOG_CATEGORY_CREATE = "Creating %s category record(s)"
LOG_CATEGORY_DUPLICATES = "Category creation blocked because request contains duplicates: %s"
LOG_CATEGORY_EXISTS = "Category creation blocked because names already exist: %s"
LOG_CATEGORY_CREATED_SINGLE = "Category created successfully with id=%s"
LOG_CATEGORY_CREATED_MANY = "Created %s categories successfully"
LOG_CATEGORY_FETCHED_ALL = "Fetched %s categories"
LOG_CATEGORY_FETCHED_PAGE = "Fetched categories page=%s limit=%s total=%s"
LOG_CATEGORY_NOT_FOUND = "Category with id=%s not found for deletion"
LOG_CATEGORY_DELETE_PROD_BLOCKED = "Attempted to delete category id=%s which still has products"
LOG_CATEGORY_DELETED = "Category id=%s deleted successfully"

LOG_PRODUCT_CREATE = "Creating product name=%s category_id=%s price=%s"
LOG_PRODUCT_CREATE_CAT_FAIL = "Product creation failed because category_id=%s was not found"
LOG_PRODUCT_CREATED = "Product created successfully with id=%s"
LOG_PRODUCT_PRICE_RANGE_FAIL = "Invalid price range requested: min_price=%s max_price=%s"
LOG_PRODUCT_FETCH_PAGE = "Fetched products page=%s limit=%s total=%s search=%s category_id=%s min_price=%s max_price=%s sort_by=%s order=%s"
LOG_PRODUCT_NOT_FOUND = "Product lookup failed for id=%s"
LOG_PRODUCT_FETCHED = "Fetched product with id=%s"
LOG_PRODUCT_UPDATE_START = "Updating product id=%s"
LOG_PRODUCT_UPDATE_CAT_FAIL = "Product update failed because category_id=%s was not found"
LOG_PRODUCT_UPDATE_SUCCESS = "Product updated successfully with id=%s"
LOG_PRODUCT_DELETE_START = "Soft deleting product id=%s"
LOG_PRODUCT_DELETE_SUCCESS = "Product soft deleted successfully with id=%s"

# Success Messages
CATEGORY_CREATED = "Category created successfully"
CATEGORIES_CREATED = "Categories created successfully"
CATEGORIES_FETCHED = "Categories fetched successfully"
CATEGORY_DELETED = "Category deleted successfully"

PRODUCT_CREATED = "Product created successfully"
PRODUCTS_FETCHED = "Products fetched successfully"
PRODUCT_FETCHED = "Product fetched successfully"
PRODUCT_UPDATED = "Product updated successfully"
PRODUCT_DELETED = "Product deleted successfully"

LOGIN_SUCCESS = "Login successful"

# Error Messages - General
REQUEST_FAILED = "Request failed"
VALIDATION_FAILED = "Validation failed"
DB_OPERATION_FAILED = "Database operation failed"
INTERNAL_SERVER_ERROR = "Internal server error"
UNAUTHORIZED = "Unauthorized"
TOKEN_MISSING = "Authentication token is missing"
INVALID_CREDENTIALS = "Could not validate credentials"

# Error Messages - Category
CATEGORY_NOT_FOUND = "Category not found"
CATEGORY_NOT_FOUND_DETAIL = "Category with specified ID does not exist"
CATEGORY_EXISTS = "Category already exists"
DUPLICATE_CATEGORIES = "Duplicate category names in request"
DELETE_PRODUCTS_FIRST = "First delete the added products of this category"

# Error Messages - Product
PRODUCT_NOT_FOUND = "Product not found"
PRODUCT_NOT_FOUND_DETAIL = "Product with specified ID does not exist"
INVALID_PRICE_RANGE = "Invalid price range"
INVALID_PRICE_RANGE_DETAIL = "min_price cannot be greater than max_price"

# Error Templates (Dynamic)
ERR_TEMPLATE_DUP_CATEGORIES = "Duplicate category names found: {}"
ERR_TEMPLATE_CAT_EXISTS = "Category name(s) already exist: {}"
ERR_TEMPLATE_CAT_ID_NOT_FOUND = "Category with id {} does not exist"
ERR_TEMPLATE_PROD_ID_NOT_FOUND = "Product with id {} does not exist"

# Schema Validation Messages
VAL_CAT_NAME_EMPTY = "Category name cannot be empty"
VAL_CAT_NAME_LETTERS = "Category name can contain only letters and spaces"
VAL_PROD_NAME_EMPTY = "Product name cannot be empty"
REGEX_CAT_NAME = r"[A-Za-z]+(?: [A-Za-z]+)*"

# Response Keys
KEY_SUCCESS = "success"
KEY_STATUS_CODE = "statusCode"
KEY_MESSAGE = "message"
KEY_ERROR = "error"
KEY_DATA = "data"
KEY_TOTAL = "total"
KEY_ITEMS = "items"
KEY_CATEGORY_ID = "category_id"

# Search Templates
TEMPLATE_SEARCH_TERM = "%{}%"

# Internal and Config
DB_DIALECT_PSQL = "postgresql+psycopg"
ALGORITHM_HS256 = "HS256"
ENV_FILE = ".env"
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"

# Common Strings
UNKNOWN = "unknown"
SUB = "sub"
ACCESS_TOKEN = "access_token"
BEARER = "Bearer"
WWW_AUTHENTICATE = "WWW-Authenticate"
BCRYPT = "bcrypt"
AUTO = "auto"
PRICE = "price"
ASC = "asc"
DESC = "desc"
CREATED_AT = "created_at"
EXP = "exp"

# Analytics & Tracking Strings
TABLE_USER_ACTIVITY_LOGS = "user_activity_logs"
TAG_TRACKING = "Tracking"
LOG_TRACKING_EVENTS_QUEUED = "Queued %d tracking events for async processing"
LOG_TRACKING_EVENTS_SAVED = "Saved %d tracking events successfully"
TRACKING_EVENTS_ACCEPTED = "Tracking events accepted for processing"

# Recommendation Strings
TAG_RECOMMENDATIONS = "Recommendations"
RECOMMENDATIONS_GENERATED = "Recommendations generated successfully"

# Analytics Strings
TAG_ANALYTICS = "Admin Analytics"
VISUALIZATION_DATA_GENERATED = "Visualization data aggregated successfully"
FORBIDDEN_ADMIN_ONLY = "Access forbidden. Admin privileges required."
