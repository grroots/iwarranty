# ==================== GENERAL MESSAGES ====================

WELCOME = """
👋 Welcome to iWarranty Bot!

I will help you connect with service centers to repair your devices.

Choose an action from the menu below.
"""

HELP_CLIENT = """
📱 *Help - Client*

*Available commands:*
/start - Start working with the bot
/help - Help
/language - Change language
/new_request - Create new request
/my_requests - My requests
/find_service - Find service center

*How to create a request:*
1️⃣ Press /new_request
2️⃣ Enter device details
3️⃣ Describe the problem
4️⃣ Add photos (up to 3)
5️⃣ Choose service center

If you have questions: @iwarranty_support
"""

HELP_SERVICE_CENTER = """
🔧 *Help - Service Center*

*Available commands:*
/start - Start working
/help - Help
/language - Change language
/active_requests - Active requests
/my_stats - Statistics
/price_list - Price list

*How to work with requests:*
• You will receive notification about new requests
• Accept or reject request
• Update request status
• Communicate with client via chat

For questions: @iwarranty_support
"""

CHOOSE_LANGUAGE = """
🌐 Ընտրեք լեզու / Выберите язык / Choose language

Your current language: English 🇬🇧
"""

LANGUAGE_CHANGED = "✅ Language changed to English"

UNKNOWN_COMMAND = """
❓ Unknown command.

Use /help to view the list of available commands.
"""

SOMETHING_WENT_WRONG = """
❌ Something went wrong.

Please try again or contact support @iwarranty_support
"""

# ==================== REGISTRATION ====================

REGISTRATION_START = """
📝 Registration

Choose your role.
"""

REGISTRATION_NAME = """
👤 Enter your name.

Example: Armen Harutyunyan
"""

REGISTRATION_PHONE = """
📞 Enter your phone number.

Format: +374XXXXXXXX
Example: +37412345678
"""

REGISTRATION_COMPLETE_CLIENT = """
✅ Registration complete!

You are registered as *Client*.

Now you can create a request by pressing /new_request
"""

REGISTRATION_COMPLETE_SC = """
✅ Registration complete!

You are registered as *Service Center*.

Your account is under review. You will receive a notification when it is approved.
"""

INVALID_PHONE = """
❌ Invalid phone number.

Please enter a valid phone number in format +374XXXXXXXX
"""

# ==================== REQUEST CREATION ====================

REQUEST_START = """
📱 New request

Let's start creating a request. I will guide you step by step.
"""

REQUEST_DEVICE_TYPE = """
🔧 Choose device type.
"""

REQUEST_DEVICE_BRAND = """
🏭 Enter device manufacturer (brand).

Example: Samsung, Apple, LG, Sony
"""

REQUEST_DEVICE_MODEL = """
📲 Enter device model.

Example: Galaxy S23, iPhone 14 Pro, OLED55C1
"""

REQUEST_PROBLEM_DESCRIPTION = """
📝 Describe the problem in detail.

Example:
- Screen is broken
- Does not turn on
- Battery drains quickly
- Sound does not work

Maximum 1000 characters.
"""

# ✅ ADDED CONSTANTS FOR FSM
SELECT_DEVICE_TYPE = "Select device type"
ENTER_BRAND = "Enter brand"
ENTER_MODEL = "Enter model"
DESCRIBE_PROBLEM = "Describe the problem"
UPLOAD_PHOTOS = "Add photos"
SELECT_DISTRICT = "Select district"
SELECT_SERVICE_CENTER = "Select service center"
SELECTED = "Selected"
BRAND_INVALID = "Invalid brand"
MODEL_INVALID = "❌ Invalid device model"
DESCRIPTION_INVALID = "❌ Description is too short or contains invalid characters"
PHOTO_RECEIVED = "📸 Photo received ({count}/3)"

REQUEST_PHOTOS = """
📸 Send a Device Photos (up to 3 images)։

When attached photos, press 'Done' button.
You can also skip this step by pressing 'Continue without photo' button.
"""

REQUEST_DISTRICT = """
📍 Choose Yerevan district where the device is located.
"""

REQUEST_SELECT_SERVICE_CENTER = """
🔧 Service centers in {district} district:

Choose a service center to send the request.
"""

NO_SERVICE_CENTERS = """
😔 Unfortunately, no service centers found in {district} district.

Please choose another district.
"""

# ✅ ADDED CONSTANT
REQUEST_SUMMARY = """
📋 Check request data:

🔧 Device type: {device_type}
🏭 Brand: {brand}
📱 Model: {model}
📝 Problem: {description}
📍 District: {district}

🏢 Service center:
{sc_name}
📞 {sc_phone}
📍 {sc_address}
"""

REQUEST_CONFIRM = """
✅ Request confirmation

*Device:* {device_type} - {device_brand} {device_model}
*Problem:* {problem}
*Photos:* {photo_count}
*District:* {district}
*Service Center:* {sc_name}

Confirm request?
"""

REQUEST_CREATED = """
✅ Request created!

📋 Request ID: {request_id}

The service center will receive a notification and will contact you.

You can track the request via /my_requests
"""

REQUEST_CREATE_ERROR = "❌ Error creating request. Try again later."

REQUEST_CANCELLED = """
❌ Request creation cancelled.

Press /new_request to try again.
"""

DESCRIPTION_TOO_LONG = """
❌ Description is too long.

Please enter maximum 1000 characters.
"""

# ==================== VIEWING REQUESTS ====================

MY_REQUESTS_EMPTY = """
📋 You don't have any requests yet.

Press /new_request to create your first request.
"""

MY_REQUESTS_LIST = """
📋 Your requests ({count}):
"""

REQUEST_DETAILS = """
📱 Request #{request_id}

*Status:* {status}
*Device:* {device_brand} {device_model} ({device_type})
*Problem:* {problem}

*Service Center:* {sc_name}
*Phone:* {sc_phone}

*Created:* {created_at}
*Updated:* {updated_at}
"""

# ==================== STATUSES ====================

STATUS_NEW = "🆕 New"
STATUS_ACCEPTED = "✅ Accepted"
STATUS_DIAGNOSTICS = "🔍 Diagnostics"
STATUS_WAITING_APPROVAL = "⏳ Waiting for approval"
STATUS_IN_REPAIR = "🔧 In repair"
STATUS_READY = "✨ Ready"
STATUS_COMPLETED = "🎉 Completed"
STATUS_CANCELLED = "❌ Cancelled"
STATUS_REJECTED = "🚫 Rejected"

# ==================== SERVICE CENTER ====================

SC_NEW_REQUEST_NOTIFICATION = """
🔔 New request!

*Request:* #{request_id}
*Device:* {device_brand} {device_model}
*Problem:* {problem}

*Client:* {client_name}
*Phone:* {client_phone}

Accept request?
"""

SC_REQUEST_ACCEPTED = """
✅ Request accepted!

Client will receive a notification. You can start working.
"""

SC_REQUEST_REJECTED = """
🚫 Request rejected.

Client will receive a notification.
"""

SC_ACTIVE_REQUESTS_EMPTY = """
📋 You have no active requests.
"""

SC_STATS = """
📊 Your statistics

*Total requests:* {total}
*Active:* {active}
*Completed:* {completed}
*Rejected:* {rejected}

*This month:* {this_month}
"""

# ==================== PRICE LIST ====================

PRICE_LIST_MENU = """
💰 Price list management

Choose action.
"""

PRICE_LIST_EMPTY = """
📋 Your price list is empty.

Add services and prices.
"""

PRICE_LIST_VIEW = """
💰 Your price list:

{items}

Total: {count} services.
"""

PRICE_LIST_ADD_SERVICE = """
➕ Adding new service

Enter service name.

Example: Screen replacement, Battery replacement
"""

PRICE_LIST_ADD_PRICE = """
💵 Enter price.

Format: MIN-MAX
Example: 5000-15000

Or fixed price: 10000
"""

PRICE_LIST_ADDED = """
✅ Service added to price list!

*{service_name}*
Price: {price_min} - {price_max} AMD
"""

INVALID_PRICE = """
❌ Invalid price format.

Examples:
• 10000 (fixed price)
• 5000-15000 (range)
• 5000 - 15000 (with spaces)
"""

# ==================== CHAT ====================

CHAT_START = """
💬 Chat - Request #{request_id}

You can write messages. They will be sent to {other_party}.

Use /cancel to exit chat.
"""

CHAT_NEW_MESSAGE = """
💬 New message for request #{request_id}

*{sender_name}:*
{message}
"""

CHAT_STARTED = "💬 Chat started"
REQUEST_NOT_FOUND = "❌ Request not found"
NO_CHAT_ACCESS = "🚫 You don't have access to this chat"
CHAT_INSTRUCTION = "💬 Write a message and it will be sent to the other party.\n\nUse the buttons below for navigation."
NO_ACTIVE_CHAT = "❌ No active chat. Open chat through a request."
MESSAGE_SENT = "Message sent"
MESSAGE_SEND_ERROR = "Error sending message. Try again later."
CHAT_HISTORY = "Chat history"
NO_CHAT_HISTORY = "Chat history is empty"
MORE_MESSAGES = "More messages"
TOTAL = "total"
CHAT_ENDED = "💬 Chat ended"
REQUEST_ID = "Request №"
CHAT_WITH = "Chat with"
FROM = "From"
COMMENT = "Comment"

# ==================== BUTTONS ====================

BTN_CLIENT = "👤 Client"
BTN_SERVICE_CENTER = "🔧 Service Center"
BTN_NEW_REQUEST = "📱 New request"
BTN_MY_REQUESTS = "📋 My requests"
BTN_FIND_SERVICE = "🔍 Find service center"
BTN_ACTIVE_REQUESTS = "📋 Active requests"
BTN_MY_STATS = "📊 Statistics"
BTN_PRICE_LIST = "💰 Price list"
BTN_CONFIRM = "✅ Confirm"
BTN_CANCEL = "❌ Cancel"
BTN_ACCEPT = "✅ Accept"
BTN_REJECT = "🚫 Reject"
BTN_UPDATE_STATUS = "🔄 Update status"
BTN_CHAT = "💬 Chat"
BTN_SKIP_PHOTOS = "➡️ Continue without photo"
BTN_DONE_PHOTOS = "✅ Done"
BTN_ADD = "➕ Add"
BTN_VIEW = "👁 View"
BTN_EDIT = "✏️ Edit"
BTN_DELETE = "🗑 Delete"
BTN_BACK = "◀️ Back"
BTN_ARMENIAN = "🇦🇲 Հայերեն"
BTN_RUSSIAN = "🇷🇺 Русский"
BTN_ENGLISH = "🇬🇧 English"

# ==================== DEVICE TYPES ====================

DEVICE_SMARTPHONE = "📱 Smartphone"
DEVICE_TABLET = "📱 Tablet"
DEVICE_LAPTOP = "💻 Laptop"
DEVICE_TV = "📺 TV"
DEVICE_SMARTWATCH = "⌚️ Smartwatch"
DEVICE_HEADPHONES = "🎧 Headphones"
DEVICE_CAMERA = "📷 Camera"
DEVICE_OTHER = "🔧 Other"

# ==================== DISTRICTS ====================

DISTRICT_AJAPNYAK = "Ajapnyak"
DISTRICT_ARABKIR = "Arabkir"
DISTRICT_AVAN = "Avan"
DISTRICT_DAVTASHEN = "Davtashen"
DISTRICT_EREBUNI = "Erebuni"
DISTRICT_KANAKER_ZEYTUN = "Kanaker-Zeytun"
DISTRICT_KENTRON = "Kentron"
DISTRICT_MALATIA_SEBASTIA = "Malatia-Sebastia"
DISTRICT_NOR_NORK = "Nor Nork"
DISTRICT_NORK_MARASH = "Nork-Marash"
DISTRICT_NUBARASHEN = "Nubarashen"
DISTRICT_SHENGAVIT = "Shengavit"

# ==================== CLIENT NOTIFICATIONS ====================

CLIENT_REQUEST_ACCEPTED = """
✅ Your request has been accepted!

*Request:* #{request_id}
*Service Center:* {sc_name}
*Phone:* {sc_phone}

The service center will contact you.
"""

CLIENT_REQUEST_REJECTED = """
🚫 Your request has been rejected

*Request:* #{request_id}
*Service Center:* {sc_name}

You can create a new request or choose another service center.
"""

CLIENT_STATUS_UPDATED = """
🔄 Request status updated

*Request:* #{request_id}
*New status:* {status}

{comment}
"""

# ==================== ERRORS ====================

ERROR_NOT_REGISTERED = """
❌ You are not registered yet.

Press /start to register.
"""

ERROR_SC_NOT_APPROVED = """
⏳ Your account is not approved yet.

Please wait for administrator approval.
"""

ERROR_REQUEST_NOT_FOUND = """
❌ Request not found.

Check request ID and try again.
"""

ERROR_NO_PERMISSION = """
🚫 You don't have permission for this action.
"""

ERROR_INVALID_INPUT = """
❌ Invalid data.

Please check the format and try again.
"""

ERROR_OCCURRED = "❌ An error occurred. Try again later."
NETWORK_ERROR = "🌐 Network error. Check your internet connection."
TIMEOUT_ERROR = "⏱ Request timeout. Try again."
BAD_REQUEST_ERROR = "❌ Invalid request. Try again."
TELEGRAM_ERROR = "⚠️ Telegram API error. Try again later."
UNKNOWN_ERROR = "❌ Unknown error. Contact support."
BOT_BLOCKED_ERROR = "🚫 You have blocked the bot"
FLOOD_ERROR = "⚠️ Too many requests. Wait a moment."

# ==================== FIND SERVICE CENTER ====================

FIND_SERVICE = """
🔍 Find service center

In this section you can:
• View service centers by district
• Check price lists
• See contact information
• Read reviews
"""

SELECT_DISTRICT_FOR_SEARCH = """
🔍 Service center search

Select Yerevan administrative district.
"""

NO_DISTRICTS_AVAILABLE = """
😕 No available districts.

Try again later.
"""

NO_SERVICE_CENTERS_IN_DISTRICT = """
😕 No available service centers in {district} district.

Try selecting another district.
"""

SERVICE_CENTERS_LIST = """
🔧 Service centers in {district} district

Found: {count}

Select center to view details.
"""

SERVICE_CENTER_DETAILS = """
🔧 *{name}*

📍 *Address:* {address}
📞 *Phone:* {phone}
🕐 *Working hours:* {working_hours}
🔧 *Specialization:* {specializations}

📊 *Request limit:* {monthly_limit}
📈 *Accepted this month:* {current_count}
"""

SERVICE_CENTER_NOT_FOUND = """
❌ Service center not found.

It may have been deleted or deactivated.
"""

NOT_SPECIFIED = "Not specified"

BTN_VIEW_PRICE_LIST = "💰 Price list"
BTN_CREATE_REQUEST_TO_SC = "📱 Create request"
BTN_BACK_TO_LIST = "◀️ Back to list"

PRICE_LIST_NOT_AVAILABLE = """
💰 Price list

Price list for this service center is not available yet.
"""

PRICE_LIST_HEADER = """
💰 SC {center_id} price list
"""

REDIRECTING_TO_CREATE_REQUEST = """
📝 Redirecting to request creation...

We will now start the request creation process for the selected service center.
"""

SESSION_EXPIRED = """
⏱ Session expired.

Please start search again: /find_service
"""