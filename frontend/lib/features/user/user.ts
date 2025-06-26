import { appi as api } from '@lib/api';


export const submitUserInfo = async (data: {
    fullName: string,
    birthDate: string,
    profession: number | null
}) => await api.post('user/set-info', {
    full_name: data.fullName,
    birth_date: data.birthDate,
    profession: data.profession
});

export const getUserInterests = async (q: string) => await api.get(`interest/search-interest?q=${q}`);

export const submitUserInterests = async (data: {
    interests: [
        { id: number, category_id: number }
    ]
}) => await api.post("interest/add-interest", data);