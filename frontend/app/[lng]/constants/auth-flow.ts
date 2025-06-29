// auth-flow.ts

export const FLOW_TYPE = {
    SIGNUP: 'signup' as const,
    LOGIN: 'login' as const,
    FORGOT_PASSWORD: 'forgot_password' as const,
};

export const SIGNUP_STEPS = {
    PASSWORD: `${FLOW_TYPE.SIGNUP}-password` as const,
    OTP: `${FLOW_TYPE.SIGNUP}-otp_step` as const,
};

export const LOGIN_STEPS = {
    PASSWORD: `${FLOW_TYPE.LOGIN}-password` as const,
};

export const FORGOT_PASSWORD_STEPS = {
    OTP: `${FLOW_TYPE.FORGOT_PASSWORD}-otp_step` as const,
    NEW_PASSWORD: `${FLOW_TYPE.FORGOT_PASSWORD}-new_password` as const,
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

export const LOGIN = 'log-in';
export const LOGIN_PASSWORD = `${LOGIN}/password`

export const FORGOT_PASSWORD = `${LOGIN}/forgot-password`;
export const FORGOT_PASSWORD_OTP = `${FORGOT_PASSWORD}/verify-otp`;
export const FORGOT_PASSWORD_RESET = `${FORGOT_PASSWORD}/reset-password`;

export const stepToUrl = (step: AuthStep): string | undefined => {
    switch (step) {
        case SIGNUP_STEPS.PASSWORD:
        case LOGIN_STEPS.PASSWORD:
            return "password";

        case SIGNUP_STEPS.OTP:
        case FORGOT_PASSWORD_STEPS.OTP:
            return "verify-otp";

        case FORGOT_PASSWORD_STEPS.NEW_PASSWORD:
            return "reset-password";

        default:
            return undefined;
    };
}
