import { AccountControl } from '../features/auth/AccountControl';
import { ChatbotPanel } from '../features/chat/ChatbotPanel';
import type { IndexedDbChatConversationStore } from '../features/chat/storage/chatConversationStore';
import type { ChatAction } from '../features/chat/actionContract';
import type { ChatUiContext } from '../features/chat/conversationContract';
import type { DetailRequestState } from './mapAppTypes';
import { FeatureErrorBoundary } from '../shared/FeatureErrorBoundary';

type AppHeaderProps = {
  isChatOpen: boolean;
  chatConversationStore?: IndexedDbChatConversationStore;
  onChatOpenChange?: (isOpen: boolean) => void;
  onUiAction?: (action: ChatAction, source?: 'auto') => boolean;
  chatUiContext?: ChatUiContext;
  chatDetailState?: DetailRequestState;
};

export function AppHeader({ isChatOpen, chatConversationStore, chatDetailState, chatUiContext, onChatOpenChange, onUiAction }: AppHeaderProps) {
  return (
    <header aria-label="계정과 도움" className="app-bar">
      <div className="app-header-actions">
        <FeatureErrorBoundary feature="chatbot">
          <ChatbotPanel
            open={isChatOpen}
            detailState={chatDetailState}
            onOpenChange={onChatOpenChange}
            onUiAction={onUiAction}
            store={chatConversationStore}
            uiContext={chatUiContext}
          />
        </FeatureErrorBoundary>
        <FeatureErrorBoundary feature="account">
          <AccountControl />
        </FeatureErrorBoundary>
      </div>
    </header>
  );
}
