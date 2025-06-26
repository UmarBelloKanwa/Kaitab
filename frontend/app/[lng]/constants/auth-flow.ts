// auth-flow.ts

export const FLOW_TYPE = {
    SIGNUP: 'signup' as const,
    LOGIN: 'login' as const,
    FORGOT_PASSWORD: 'forgot_password' as const,
};

export const SIGNUP_STEPS = {
    CONTACT: 'user_contact' as const,
    PASSWORD: 'password' as const,
    OTP: 'otp_step' as const,
    USER_INFO: 'user_info' as const,
};

export const LOGIN_STEPS = {
    CONTACT: 'user_contact' as const,
    PASSWORD: 'password' as const,
};

export const FORGOT_PASSWORD_STEPS = {
    CONTACT: 'user_contact' as const,
    OTP: 'otp_step' as const,
    NEW_PASSWORD: 'new_password' as const,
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

export const CREATE_ACCOUNT = 'sign-up';
export const CREATE_ACCOUNT_PASSWORD = `${CREATE_ACCOUNT}/password`;
export const CREATE_ACCOUNT_OTP = `${CREATE_ACCOUNT}/verify-otp`;
export const CREATE_ACCOUNT_USER_INFO = `${CREATE_ACCOUNT}/user-info`;

export const LOGIN = 'log-in';
export const FORGOT_PASSWORD = `${LOGIN}/forgot-password`;
export const FORGOT_PASSWORD_OTP = `${FORGOT_PASSWORD}/verify-otp`;
export const FORGOT_PASSWORD_RESET = `${FORGOT_PASSWORD}/reset-password`;

export const stepToUrl = (step: string) => {
    if (step == SIGNUP_STEPS.PASSWORD || step == LOGIN_STEPS.PASSWORD) return "password";
    if (step == SIGNUP_STEPS.OTP || step == FORGOT_PASSWORD_STEPS.OTP) return "verify-otp";
    if (step == SIGNUP_STEPS.USER_INFO) return "user-info";
    if (step == FORGOT_PASSWORD_STEPS.NEW_PASSWORD) return "reset-password";
};

export type UserProfession = 'author' | 'student' | 'learner' | 'educator';