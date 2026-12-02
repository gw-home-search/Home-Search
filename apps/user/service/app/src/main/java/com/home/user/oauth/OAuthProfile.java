package com.home.user.oauth;

import com.home.application.user.OAuthLoginCommand;
import com.home.domain.user.OAuthProvider;
import com.home.domain.user.UserProfile;
import java.time.Instant;

public record OAuthProfile(String providerSubject, UserProfile profile) {
    public OAuthLoginCommand toLoginCommand(OAuthProvider provider) {
        return new OAuthLoginCommand(provider, providerSubject, profile, Instant.now());
    }
}
