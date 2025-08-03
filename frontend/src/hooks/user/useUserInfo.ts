import * as React from "react";
import { getUserProfessions, submitUserInfo } from "@/lib/features/user/user";
import { useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';

export default function useUserInfoPage() {

    const t = useTranslations('user.userInfo');
    type ProfessionOption = { id: number; name: string };
    type UserInfo = {
        fullName: string
        birthDate: string,
        professionIds: number[],
    };
    type Errors = {
        fullName: string
        birthDate: string,
        profession: string,
        general: string,
    };

    const router = useRouter();

    const main = { fullName: '', birthDate: '', profession: "", general: "" }
    const [userInfo, setUserInfo] = React.useState<UserInfo>({ fullName: '', birthDate: '', professionIds: [] });
    const [errors, setErrors] = React.useState<Errors>({ ...main });
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const [openProfessions, setOpenProfessions] = React.useState(false);
    const [professionOptions, setProfessionOptions] = React.useState<ProfessionOption[]>([]);
    const [loadingOptions, setLoadingOptions] = React.useState(false);

    const handleOpenProfessions = () => {
        setOpenProfessions(true);
        setLoadingOptions(true);
        getUserProfessions('')
            .then((options: ProfessionOption[]) => {
                setProfessionOptions(options);
            })
            .catch((err) => {
                setErrors(err);
            })
            .finally(() => {
                setLoadingOptions(false);
            });
    };

    const handleCloseProfessions = () => {
        setOpenProfessions(false);
        setProfessionOptions([]);
    };
    const errT = useTranslations("user.userInfo.errorMessages");
    const validate = (key: keyof UserInfo, value: string) => {
        switch (key) {
            case 'fullName':
                if (!value.trim()) {
                    return errT("nameIsRequired");
                } else if (value.trim().length < 3) {
                    return errT("minLength")
                } else if (!/^[A-Za-z]+(?: [A-Za-z]+)*$/.test(value.trim())) {
                    return errT("allowFormat")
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
                    return errT("requiredDateOfBirth")
                } else if (isNaN(dob.getTime())) {
                    return errT("invalidDate");
                } else if (isFuture) {
                    return errT("dateMustbeInfast");
                } else if (isTooOld || isTooYoung) {
                    return errT("unrealisticDate");
                }
                break;
            case 'professionIds':
                if (!value || value.length === 0) {
                    return errT("userProfessionRequired");
                }
                break;
        }
    }

    const handleSetUserInfo = (key: keyof UserInfo, value: string | number) => {
        if (typeof value === 'number') {
            userInfo.professionIds.push(value);

            setUserInfo((prev) => ({ ...prev, [key]: userInfo.professionIds }))
            return;
        }
        const err = validate(key, value as string);
        setUserInfo((prev) => ({ ...prev, [key]: value }));
        setErrors((prev) => ({ ...prev, [key]: err }));
    }

    const handleSubmit = () => {
        const newErrors: Errors = { ...main };

        (Object.entries(userInfo) as [keyof UserInfo, string][]).forEach(([key, value]) => {
            const error = validate(key, value);
            const errKey: keyof Errors = key === "professionIds" ? "profession" : key as keyof Errors;
            if (error) newErrors[errKey] = error;
            else delete newErrors[errKey]; // Clean up any previous error if now valid
        });

        setErrors(newErrors);

        // Only proceed if NO error values exist
        const hasErrors = Object.values(newErrors).some(error => error);

        if (hasErrors) return;

        setIsSubmitting(true);

        const formattedDOB = new Date(userInfo.birthDate).toISOString().split("T")[0];

        submitUserInfo({
            ...userInfo,
            birthDate: formattedDOB
        })
            .then(() => {
                router.push("/user-topics");
                router.refresh();
            })
            .catch((err) => {
                if (err?.full_name) err['fullName'] = err.full_name;
                if (err?.birth_date) err['birthDate'] = err.birth_date;
                if (err?.profession_ids) err['profession'] = err.profession_ids;
                setErrors(err);
            })
            .finally(() => {
                setIsSubmitting(false);
            });
    };


    return {
        errors,
        userInfo,
        handleSetUserInfo,
        isSubmitting,
        handleSubmit,
        professionOptions,
        handleOpenProfessions,
        openProfessions,
        loadingOptions,
        handleCloseProfessions,
        t
    }
}