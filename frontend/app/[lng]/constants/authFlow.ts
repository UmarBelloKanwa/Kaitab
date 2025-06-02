// authFlow.ts

export const FLOW_TYPE = {
    SIGNUP: 'signup' as const,
    LOGIN: 'login' as const,
    FORGOT_PASSWORD: 'forgot-password' as const,
};

export const SIGNUP_STEPS = {
    CONTACT: 'contact_step' as const,
    PASSWORD: 'password_step' as const,
    OTP: 'otp_step' as const,
    USER_INFO: 'user_info_step' as const,
};

export const LOGIN_STEPS = {
    CONTACT: 'contact_step' as const,
    PASSWORD: 'password_step' as const,
};

export const FORGOT_PASSWORD_STEPS = {
    CONTACT: 'contact_step' as const,
    OTP: 'otp_step' as const,
    NEW_PASSWORD: 'new_password_step' as const,
};


export type AuthFlow = {
    contact: string | null;
    step: AuthStep;
    flowType: AuthFlowType | null;
};

export type SignupStep = typeof SIGNUP_STEPS[keyof typeof SIGNUP_STEPS];
export type LoginStep = typeof LOGIN_STEPS[keyof typeof LOGIN_STEPS];
export type ForgotPasswordStep = typeof FORGOT_PASSWORD_STEPS[keyof typeof FORGOT_PASSWORD_STEPS];

export type AuthStep = SignupStep | LoginStep | ForgotPasswordStep | null;

export type AuthFlowType = typeof FLOW_TYPE[keyof typeof FLOW_TYPE];