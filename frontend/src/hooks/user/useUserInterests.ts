import React, { useState, useMemo, useEffect } from "react";
import { getUserInterests } from "@/lib/features/user/user";
import { submitUserInterests } from "@/lib/features/user/user";
import { useRouter } from 'next/navigation';

interface Category {
    id: number;
    name: string;
}

interface Interest {
    id: number;
    name: string;
    category_id: number;
    category: Category;
}

export interface UseUserInterestsProps {
    maxSelections?: number;
}

// Grouped interests by category name
type InterestMap = Record<string, Interest[]>;

export default function useUserInterests({ maxSelections = 15 }: UseUserInterestsProps = {}) {
    const router = useRouter();
    const [interestCategories, setInterestCategories] = useState<InterestMap>({});
    const [loadingInterest, setLoadingInterest] = useState(true);
    const [selectedInterests, setSelectedInterests] = useState<Interest[]>([]);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errors, setErrors] = useState({ general: "" });
    const [searchTerm, setSearchTerm] = useState("");
    const [expandedCategories, setExpandedCategories] = useState<string[]>([]);

    useEffect(() => {
        getUserInterests()
            .then((res) => {
                setInterestCategories(res.data);
                setExpandedCategories(Object.keys(res.data));
            })
            .catch((err) => {
                setErrors(err);
            })
            .finally(() => setLoadingInterest(false));
    }, []);

    const allInterests = useMemo(() => {
        return Object.values(interestCategories).flat();
    }, [interestCategories]);

    const filteredCategories = useMemo(() => {
        if (!searchTerm) {
            return Object.entries(interestCategories).reduce((acc, [category, interests]) => {
                const available = interests.filter((i) => !selectedInterests.includes(i));
                if (available.length > 0) {
                    acc[category] = available;
                }
                return acc;
            }, {} as InterestMap);
        }

        return Object.entries(interestCategories).reduce((acc, [category, interests]) => {
            const matches = interests.filter(
                (i) =>
                    i.name.toLowerCase().includes(searchTerm.toLowerCase()) &&
                    !selectedInterests.includes(i)
            );
            if (matches.length > 0) {
                acc[category] = matches;
            }
            return acc;
        }, {} as InterestMap);
    }, [searchTerm, selectedInterests, interestCategories]);

    const handleAddInterest = (interest: Interest) => {
        if (selectedInterests.length >= maxSelections) return;

        const alreadySelected = selectedInterests.some(
            (item) => item.id === interest.id
        );

        if (!alreadySelected) {
            setSelectedInterests([...selectedInterests, interest]);
        }
    };

    const handleRemoveInterest = (interestId: number) => {
        setSelectedInterests((prev) =>
            prev.filter((item) => item.id !== interestId)
        );
    };

    const handleSearchChange = (event: React.ChangeEvent<HTMLInputElement>) => {
        const value = event.target.value;
        setSearchTerm(value);
        if (value) {
            setExpandedCategories(Object.keys(filteredCategories));
        }
    };

    const handleClearSearch = () => {
        setSearchTerm("");
        setExpandedCategories(Object.keys(interestCategories));
    };

    const handleAccordionChange = (category: string) => (
        _event: React.SyntheticEvent,
        isExpanded: boolean
    ) => {
        setExpandedCategories((prev) =>
            isExpanded ? [...new Set([...prev, category])] : prev.filter((c) => c !== category)
        );
    };

    const submitInterests = () => {
        const formattedInterests = selectedInterests.map((interest: Interest) => ({
            id: interest.id,
            category_id: interest.category_id,
        }));
        setIsSubmitting(true);
        submitUserInterests({ interests: formattedInterests })
            .then((res) => {
                console.log("Successfully submitted interests:", res);
                // router.push('/'); // Redirect to home after submission
                router.refresh();
            })
            .catch((err) => {
                console.log("Errors", err);
                setErrors(err);
            })
            .finally(() => {
                setIsSubmitting(false);
            });
    };

    return {
        loadingInterest,
        selectedInterests,
        setSelectedInterests,
        searchTerm,
        setSearchTerm,
        expandedCategories,
        setExpandedCategories,
        allInterests,
        filteredCategories,
        handleAddInterest,
        handleRemoveInterest,
        handleSearchChange,
        handleClearSearch,
        handleAccordionChange,
        maxSelections,
        errors,
        submitInterests,
        isSubmitting,
    };
}
