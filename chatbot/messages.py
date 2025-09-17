GREETING = (
    "🙏 Hello and welcome! I'm your Donation Assistant! 🙏\n\n"
    "✨ I'm here to help you with your donation needs! \n\n"
    "🎯 **Choose what you'd like to do:**\n\n"
    "📍 **Find Donation Centers:**\n"
    "🏙️ Send your city name (e.g., 'New York', 'Los Angeles')\n"
    "📮 OR send your ZIP code (e.g., '10001', '90210')\n\n"
    "📋 **See Donation Items List:**\n"
    "💝 Type 'donation items' or 'items list' to see what you can donate\n\n"
    "🌟 Let's spread kindness together!"
)

DONATION_ITEMS_REQUEST = (
    "📋 **What Can You Donate?** 📋\n\n"
    "Here's a list of items that are commonly accepted at donation centers:\n\n"
)

DONATION_ITEMS_FOOTER = (
    "\n💡 **Important Notes:**\n"
    "• Always check with specific donation centers for their current needs\n"
    "• Items should be in good, usable condition\n"
    "• Some centers may have seasonal preferences\n\n"
    "🔍 **Want to find donation centers near you?**\n"
    "Just send me your city name or ZIP code!\n\n"
    "🌟 Thank you for wanting to make a difference!"
)

UNKNOWN_LOCATION = (
    "🤔 I didn't quite understand that location. Let me help you! \n\n"
    "📍 **Please share your location in one of these formats:**\n\n"
    "🏙️ City name: 'New York', 'Los Angeles', 'Chicago'\n"
    "📮 ZIP code: '10001', '90210', '60601'\n\n"
    "📋 **OR type 'donation items' to see what you can donate**\n\n"
    "💡 **Tip:** Just send the city name or ZIP code by itself for best results!\n\n"
    "I'm ready to help you find donation centers near you! 🎯✨"
)

NO_RESULTS = (
    "😔 I couldn't find any donation centers in that specific area, but don't worry!\n\n"
    "🔍 **Let's try a different approach:**\n\n"
    "🏙️ Try a nearby major city (e.g., 'Chicago' instead of a suburb)\n"
    "📮 Use a different ZIP code from your area\n"
    "🌍 Try just the city name without state (e.g., 'Austin')\n"
    "📍 Search for a larger metropolitan area nearby\n\n"
    "💝 Your desire to donate is wonderful! Let's find the perfect place for your contributions. Please try another location! ✨"
)

RESULTS_HEADER = "🎉 Great! I found {count} donation center(s) near you:\n\n"

RESULTS_FOOTER = (
    "🌟 Thank you for wanting to donate! Every contribution makes a difference.\n\n"
    "🔄 **Need something else?**\n"
    "• Search another location? Send me a new city or ZIP code!\n"
    "• See donation items list? Type 'donation items'\n\n"
    "💝 Ready to help with your next request!"
)

RESET_RESPONSE_EXISTING = (
    "🔄 **Session Reset Complete!** 🔄\n\n"
    "✨ Your conversation has been reset and you have a fresh 15-minute session.\n\n"
    "📊 **Session Info:**\n"
    "• Reset #{reset_count}\n"
    "• New expiration: 15 minutes from now\n"
    "• Previous resets: {old_reset_count}\n\n"
    "🙏 Send hi/hello to continue the conversation! \n\n"
)

RESET_RESPONSE_NEW = (
    "🔄 **New Session Started!** 🔄\n\n"
    "✨ You now have a fresh 15-minute session.\n\n"
    "🙏 Hello! I'm your Donation Assistant! 🙏\n\n"
    "I'm here to help you find nearby donation centers where you can make a real difference! 💝\n\n"
    "📍 Please share your location:\n"
    "🏙️ City name (e.g., 'New York', 'Los Angeles')\n"
    "📮 OR ZIP code (e.g., '10001', '90210')\n\n"
    "Let's spread kindness together! 🌟"
)

SESSION_EXPIRED = (
    "⏰ **Session Expired** ⏰\n\n"
    "Your previous session expired {time_expired}. No worries - I've started a fresh 15-minute session for you! ✨\n\n"
    "🙏 Welcome back! I'm your Donation Assistant! 🙏\n\n"
    "I'm here to help you find nearby donation centers where you can make a real difference! 💝\n\n"
    "📍 **To locate donation centers near you, please share your location:**\n\n"
    "🏙️ Send your city name (e.g., 'New York', 'Los Angeles')\n"
    "📮 OR send your ZIP code (e.g., '10001', '90210')\n\n"
    "🎯 Once you share your location, I'll show you the closest donation centers!\n\n"
    "💡 **Tips:**\n"
    "• Sessions last 15 minutes to keep your conversation active\n"
    "• Type 'reset' anytime to start fresh\n"
    "• Each message extends your session automatically\n\n"
    "Let's spread kindness together! Please share your location to get started. 🌟"
) 