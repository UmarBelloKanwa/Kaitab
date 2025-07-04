import { appi as api } from '@/lib/api';

export const getUserProfessions = async (q: string) => await api.get(`user/professions`);

export const submitUserInfo = async (data: {
    fullName: string,
    birthDate: string,
    professionIds: number[]
}) => await api.post('user/set-info', {
    full_name: data.fullName,
    birth_date: data.birthDate,
    profession_ids: data.professionIds
});

export const getUserInterests = async (q?: string) => await api.get(`interest/search-interest${q ? `?q=${q}` : ''}`);

export const submitUserInterests = async (data: { interests: { id: number; category_id: number; }[] }) =>
    await api.post("interest/add-interest", data);