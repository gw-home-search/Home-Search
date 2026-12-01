import type { RequestFailure } from '../http/requestFailure';
import {
  getUserFeedback,
  type UserFeedbackDefinition,
  type UserFeedbackId,
} from './feedbackCatalog';

export function feedbackForFailure(
  failure: RequestFailure | null,
  fallbackId: UserFeedbackId,
  options: Readonly<{
    notFoundId?: UserFeedbackId;
  }> = {},
): UserFeedbackDefinition {
  if (failure?.kind === 'not-found' && options.notFoundId) {
    return getUserFeedback(options.notFoundId);
  }
  return getUserFeedback(fallbackId);
}
