"""Typed runtime models for Telegram Bot API objects (6.0–10.5).

Telegram objects are open JSON records: optional fields may be omitted and new
fields may appear between API releases. Each known object has its own Python
class, while unknown fields are retained for forward compatibility.
"""
from typing import Any, Dict


class TelegramObject:
    __slots__ = ("_data",)

    def __init__(self, **fields: Any):
        object.__setattr__(self, "_data", dict(fields))

    def __getattr__(self, name: str) -> Any:
        try:
            return self._data[name]
        except KeyError:
            raise AttributeError(name) from None

    def __setattr__(self, name: str, value: Any) -> None:
        self._data[name] = value

    def __getitem__(self, key):
        return self._data[key]

    def __contains__(self, key):
        return key in self._data

    def __iter__(self):
        return iter(self._data)

    def __dir__(self):
        return sorted(set(super().__dir__()) | set(self._data))

    def to_dict(self) -> Dict[str, Any]:
        def encode(value):
            if isinstance(value, TelegramObject):
                return value.to_dict()
            if isinstance(value, list):
                return [encode(item) for item in value]
            if isinstance(value, tuple):
                return [encode(item) for item in value]
            if isinstance(value, dict):
                return {key: encode(item) for key, item in value.items()}
            if hasattr(value, "to_dict"):
                return value.to_dict()
            return value
        return {key: encode(value) for key, value in self._data.items()}

    @classmethod
    def from_dict(cls, value):
        if isinstance(value, cls):
            return value
        if not isinstance(value, dict):
            raise TypeError(f"{cls.__name__}.from_dict expects a dict")
        return cls(**value)

    def __repr__(self):
        values = ", ".join(f"{k}={v!r}" for k, v in self._data.items())
        return f"{type(self).__name__}({values})"

    def __eq__(self, other):
        if isinstance(other, dict):
            return self.to_dict() == other
        return type(self) is type(other) and self.to_dict() == other.to_dict()


_OBJECT_NAMES = """
AcceptedGiftTypes
AffiliateInfo
Animation
Audio
BackgroundFill
BackgroundFillFreeformGradient
BackgroundFillGradient
BackgroundFillSolid
BackgroundType
BackgroundTypeChatTheme
BackgroundTypeFill
BackgroundTypePattern
BackgroundTypeWallpaper
Birthdate
BotCommand
BotCommandScope
BotCommandScopeAllChatAdministrators
BotCommandScopeAllGroupChats
BotCommandScopeAllPrivateChats
BotCommandScopeChat
BotCommandScopeChatAdministrators
BotCommandScopeChatMember
BotCommandScopeDefault
BotDescription
BotFullInfo
BotName
BotShortDescription
BotSubscriptionUpdated
BusinessBotRights
BusinessConnection
BusinessInfo
BusinessIntro
BusinessLocation
BusinessMessagesDeleted
BusinessOpeningHours
BusinessOpeningHoursInterval
CallbackGame
Chat
ChatAdministratorRights
ChatBoost
ChatBoostAdded
ChatBoostRemoved
ChatBoostSource
ChatBoostSourceGiveaway
ChatBoostSourceGiftCode
ChatBoostSourcePremium
ChatBoostUpdated
ChatFullInfo
ChatInviteLink
ChatJoinRequest
ChatLocation
ChatMember
ChatMemberAdministrator
ChatMemberBanned
ChatMemberLeft
ChatMemberMember
ChatMemberOwner
ChatMemberRestricted
ChatMemberUpdated
ChatPermissions
ChatPhoto
ChatShared
ChatStatistics
ChatTheme
ChatType
Community
CommunityChatAdded
CommunityChatJoined
CommunityChatRemoved
CopyTextButton
CurrencyAmount
CustomEmoji
Dice
DirectMessagePrice
DirectMessagesTopic
DraftMessage
ExternalReplyInfo
File
ForceReply
ForumTopic
ForumTopicClosed
ForumTopicCreated
ForumTopicEdited
ForumTopicReopened
Game
GameHighScore
GeneralForumTopicHidden
GeneralForumTopicUnhidden
Gift
GiftInfo
GiftPremiumUpgrade
GiftUnique
GiftUpgrade
Giveaway
GiveawayCompleted
GiveawayCreated
GiveawayWinners
GuestMessage
InlineKeyboardButton
InlineKeyboardMarkup
InlineQuery
InlineQueryResultArticle
InlineQueryResultAudio
InlineQueryResultCachedAudio
InlineQueryResultCachedDocument
InlineQueryResultCachedGif
InlineQueryResultCachedMpeg4Gif
InlineQueryResultCachedPhoto
InlineQueryResultCachedSticker
InlineQueryResultCachedVideo
InlineQueryResultCachedVoice
InlineQueryResultContact
InlineQueryResultDocument
InlineQueryResultGame
InlineQueryResultGif
InlineQueryResultLocation
InlineQueryResultMpeg4Gif
InlineQueryResultPhoto
InlineQueryResultVenue
InlineQueryResultVideo
InlineQueryResultVoice
InputContactMessageContent
InputInvoiceMessageContent
InputLocationMessageContent
InputMediaAnimation
InputMediaAudio
InputMediaDocument
InputMediaPhoto
InputMediaVideo
InputMediaVoiceNote
InputPaidMedia
InputPaidMediaPhoto
InputPaidMediaVideo
InputPollOption
InputProfilePhotoAnimated
InputProfilePhotoStatic
InputSticker
InputStoryContent
InputStoryContentPhoto
InputStoryContentVideo
InputTextMessageContent
InputVenueMessageContent
Invoice
KeyboardButton
KeyboardButtonPollType
KeyboardButtonRequestChat
KeyboardButtonRequestUsers
LabeledPrice
LinkPreviewOptions
Location
LoginUrl
MaskPosition
MaybeInaccessibleMessage
ManagedBotUpdated
MenuButton
MenuButtonCommands
MenuButtonDefault
MenuButtonWebApp
Message
MessageAutoDeleteTimerChanged
MessageEntity
MessageGenerationStopped
MessageId
MessageOrigin
MessageOriginChannel
MessageOriginChat
MessageOriginHiddenUser
MessageOriginUser
MessageReactionCountUpdated
MessageReactionUpdated
PaidMedia
PaidMediaInfo
PaidMediaPreview
PaidMediaPurchased
PassportData
PassportFile
PassportElementErrorDataField
PassportElementErrorFile
PassportElementErrorFiles
PassportElementErrorFrontSide
PassportElementErrorReverseSide
PassportElementErrorSelfie
PassportElementErrorTranslationFile
PassportElementErrorTranslationFiles
PassportElementErrorUnspecified
PhotoSize
Poll
PollAnswer
PollOption
PreCheckoutQuery
PreparedInlineMessage
ProximityAlertTriggered
ReactionCount
ReactionType
ReactionTypeCustomEmoji
ReactionTypeEmoji
ReactionTypePaid
ReplyKeyboardMarkup
ReplyKeyboardRemove
ReplyParameters
ResponseParameters
RichBlockAnimation
RichBlockAudio
RichBlockBlockQuotation
RichBlockButtons
RichBlockCollage
RichBlockDetails
RichBlockDivider
RichBlockDocument
RichBlockExpandableBlockQuotation
RichBlockFooter
RichBlockList
RichBlockMap
RichBlockMathematicalExpression
RichBlockParagraph
RichBlockPhoto
RichBlockPreformatted
RichBlockPullQuotation
RichBlockSectionHeading
RichBlockSlideshow
RichBlockTable
RichBlockThinking
RichBlockVideo
RichBlockVoiceNote
RichMessage
RichMessageButton
RichText
RichTextAnchor
RichTextAnchorLink
RichTextBankCardNumber
RichTextBold
RichTextBotCommand
RichTextButton
RichTextCashtag
RichTextCode
RichTextCustomEmoji
RichTextDateTime
RichTextEmailAddress
RichTextHashtag
RichTextItalic
RichTextMarked
RichTextMathematicalExpression
RichTextMention
RichTextPhoneNumber
RichTextReference
RichTextReferenceLink
RichTextSpoiler
RichTextStrikethrough
RichTextSubscript
RichTextSuperscript
RichTextTextMention
RichTextTonAddress
RichTextUnderline
RichTextUrl
SentWebAppMessage
SharedUser
SharedWidgetQuery
ShippingAddress
ShippingOption
ShippingQuery
StarAmount
StarTransaction
Sticker
StickerSet
Story
StoryArea
StoryAreaPosition
StoryAreaType
SuggestedPostInfo
SuggestedPostParameters
SuggestedPostPrice
SwitchInlineQueryChosenChat
TextQuote
TransactionPartner
TransactionPartnerAffiliateProgram
TransactionPartnerFragment
TransactionPartnerOther
TransactionPartnerTelegramApi
TransactionPartnerTelegramAds
TransactionPartnerUser
TransactionPartnerChat
TransactionPartnerPaidMedia
UniqueGift
UniqueGiftInfo
UniqueGiftModel
UniqueGiftSymbol
Update
User
UserProfilePhotos
Venue
Video
VideoChatEnded
VideoChatParticipantsInvited
VideoChatScheduled
VideoNote
Voice
WebAppData
WebAppInfo
WebAppUser
WebhookInfo
Widget
WidgetQuery
WidgetQueryType
WidgetQueryTypeData
WidgetQueryTypeSentTransaction
WidgetQueryTypeSignData
WidgetQueryWallet
WriteAccessAllowed
ChosenInlineResult
AreaPosition
BotAccessSettings
CallbackQuery
ChatBackground
ChatOwnerChanged
ChatOwnerLeft
ChatShareTheme
ChatShareThemeBackdrop
ChatShareThemeBackdrops
ChatShareThemeEmoji
ChatShareThemeUniqueGift
Checklist
ChecklistTask
ChecklistTasksAdded
ChecklistTasksDone
Contact
DirectMessagePriceChanged
DisabledButton
Document
EmojiType
EmojiTypeCustomEmoji
EmojiTypeEmoji
EncryptedCredentials
EncryptedPassportElement
EphemeralMessageParameters
GiftBackground
Gifts
InaccessibleMessage
InlineQueryResult
InlineQueryResultsButton
InputChecklist
InputChecklistTask
InputFile
InputMedia
InputMediaLink
InputMediaLivePhoto
InputMediaLocation
InputMediaSticker
InputMediaVenue
InputMessageContent
InputPaidMediaLivePhoto
InputPollMedia
InputPollOptionMedia
InputProfilePhoto
InputRichBlock
InputRichBlockAnchor
InputRichBlockAnimation
InputRichBlockAudio
InputRichBlockBlockQuotation
InputRichBlockButtons
InputRichBlockCollage
InputRichBlockDetails
InputRichBlockDivider
InputRichBlockDocument
InputRichBlockExpandableBlockQuotation
InputRichBlockFooter
InputRichBlockList
InputRichBlockListItem
InputRichBlockMap
InputRichBlockMathematicalExpression
InputRichBlockParagraph
InputRichBlockPhoto
InputRichBlockPreformatted
InputRichBlockPullQuotation
InputRichBlockSectionHeading
InputRichBlockSlideshow
InputRichBlockTable
InputRichBlockThinking
InputRichBlockVideo
InputRichBlockVoiceNote
InputRichMessage
InputRichMessageContent
InputRichMessageMedia
InputSharedWidgetMessageContent
InputWidgetMessageContent
KeyboardButtonRequestManagedBot
KeyboardButtonRequestUser
Link
LivePhoto
LocationAddress
ManagedBotCreated
OrderInfo
OwnedGift
OwnedGiftRegular
OwnedGiftUnique
OwnedGifts
PaidMediaLivePhoto
PaidMediaPhoto
PaidMediaVideo
PaidMessagePriceChanged
PaidMessagesWaived
PassportElementError
PollMedia
PollOptionAdded
PollOptionDeleted
PreparedKeyboardButton
RefundedPayment
RevenueWithdrawalState
RevenueWithdrawalStateFailed
RevenueWithdrawalStatePending
RevenueWithdrawalStateSucceeded
RichBlock
RichBlockAnchor
RichBlockCaption
RichBlockListItem
RichBlockTableCell
SentGuestMessage
StarTransactions
StoryAreaTypeLink
StoryAreaTypeLocation
StoryAreaTypeSuggestedReaction
StoryAreaTypeUniqueGift
StoryAreaTypeWeather
SuccessfulPayment
SuggestedPostApprovalFailed
SuggestedPostApproved
SuggestedPostDeclined
SuggestedPostPaid
SuggestedPostRefunded
TonNft
TonNftAttribute
TonWalletCard
TonWalletCardSticker
TonWalletTransfer
UniqueGiftBackdrop
UniqueGiftBackdropColors
UniqueGiftColors
UserChatBoosts
UserProfileAudios
UserRating
UserShared
UsersShared
VideoChatStarted
VideoQuality
""".split()

class BotFullInfo(TelegramObject):
    """Full information about the bot returned by Telegram Bot API 10.5+."""
    __annotations__ = {
        "id": int,
        "is_bot": bool,
        "first_name": str,
        "username": Any,
        "active_usernames": Any,
        "can_join_groups": bool,
        "can_read_all_group_messages": bool,
        "supports_guest_queries": bool,
        "supports_inline_queries": bool,
        "inline_query_placeholder": Any,
        "needs_inline_query_location": bool,
        "can_connect_to_business": bool,
        "has_main_web_app": bool,
        "has_topics_enabled": bool,
        "allows_users_to_create_topics": bool,
        "has_topic_sidebar": bool,
        "can_manage_bots": bool,
        "supports_join_request_queries": bool,
    }


MODEL_REGISTRY = {}


def _make_model(name):
    return type(name, (TelegramObject,), {
        "__module__": __name__,
        "__doc__": f"Telegram Bot API {name} object.",
        "__annotations__": {"_data": Dict[str, Any]},
    })


for _name in dict.fromkeys(_OBJECT_NAMES):
    MODEL_REGISTRY[_name] = (
        BotFullInfo if _name == "BotFullInfo" else _make_model(_name)
    )
    globals()[_name] = MODEL_REGISTRY[_name]


def model_for(name: str):
    return MODEL_REGISTRY.get(name, TelegramObject)


def object_from_dict(name: str, payload):
    if payload is None:
        return None
    if isinstance(payload, TelegramObject):
        return payload
    if not isinstance(payload, dict):
        return payload
    return model_for(name).from_dict(payload)


_CORE_EXPORTS = {
    "User", "Chat", "Message", "CallbackQuery", "InlineQuery", "Update",
    "InlineQueryResultArticle", "InlineQueryResultPhoto", "InlineQueryResultGif",
    "InlineKeyboardButton", "InlineKeyboardMarkup", "KeyboardButton",
    "ReplyKeyboardMarkup", "ForceReply", "Checklist", "ChecklistTask", "DisabledButton",
}
__all__ = ["TelegramObject", "MODEL_REGISTRY", "model_for",
           "object_from_dict",
           *[name for name in dict.fromkeys(_OBJECT_NAMES)
             if name not in _CORE_EXPORTS]]
