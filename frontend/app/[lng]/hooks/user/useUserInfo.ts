import * as React from "react";
import { submitUserInfo } from "@lib/features/user/user";
import { UserProfession } from "@app/constants/auth-flow";

export default function useUserInfoPage() {
    const professionOptions: UserProfession[] = ['author', 'educator', 'student', 'learner'];

    type UserInfo = {
        fullName: string
        birthDate: string,
        profession: number | null,
    };

    type Errors = Partial<Record<keyof UserInfo | 'birthDate' | 'general', string>>
    const main = { fullName: '', birthDate: '', profession: null }
    const [userInfo, setUserInfo] = React.useState<UserInfo>({ ...main });
    const [errors, setErrors] = React.useState<Errors>({});
    const [isSubmitting, setIsSubmitting] = React.useState(false);
    const validate = (key: keyof UserInfo, value: string) => {
        switch (key) {
            case 'fullName':
                if (!value.trim()) {
                    return 'Full name is required';
                } else if (value.trim().length < 3) {
                    return "Minimum characters 3 letters"
                } else if (!/^[A-Za-z]+(?: [A-Za-z]+)*$/.test(value.trim())) {
                    return 'Only letters and spaces allowed.';
                }
                break;
            case 'birthDate':
                const today = new Date();
                const dob = new Date(value);
                const age = today.getFullYear() - dob.getFullYear();
                const isFuture = dob > today;
                const isTooOld = age > 120;
                const isTooYoung = age < 5;

                if (!dob || value == null) {
                    return 'Date of birth is required'
                } else if (isNaN(dob.getTime())) {
                    return "Invalid date format."
                } else if (isFuture) {
                    return "Date must be in the past";
                } else if (isTooOld || isTooYoung) {
                    return "Unrealistic date of birth"
                }
                break;
            case 'profession':
                if (!value.trim()) {
                    return "user profession is required";
                }
                break;
        }

    }

    const handleSetUserInfo = (key: keyof UserInfo, value: string) => {
        const err = validate(key, value);
        setUserInfo((prev) => ({ ...prev, [key]: value }));
        setErrors((prev) => ({ ...prev, [key]: err }));
    }

    const handleSubmit = () => {
        const newErrors: Errors = {};

        (Object.entries(userInfo) as [keyof UserInfo, string][]).forEach(([key, value]) => {
            const error = validate(key, value);
            if (error) newErrors[key] = error;
        });
        setErrors(newErrors);
        if (!(Object.keys(newErrors).length === 0)) {
            return;
        }
        setIsSubmitting(true);

        const formattedDOB = new Date(userInfo.birthDate).toISOString().split("T")[0];

        submitUserInfo({
            ...userInfo,
            birthDate: formattedDOB
        })
            .then((res) => { setErrors({ ...main, profession: "", birthDate: "", general: "" }); })
            .catch((err) => {
                if (err?.full_name) { err['fullName'] = err.full_name; }
                if (err?.birth_date) { err['birthDate'] = err?.birth_date; }
                setErrors(err);
            }).finally(() => {
                setIsSubmitting(false);
            });
    }

    return {
        errors,
        userInfo,
        handleSetUserInfo,
        isSubmitting,
        handleSubmit,
        professionOptions
    }
}