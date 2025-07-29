import React, { useState, useMemo, useEffect } from "react";
import { getUserTopics } from "@/lib/features/user/user";
import { submitUserTopics } from "@/lib/features/user/user";
import { useRouter } from 'next/navigation';

interface Category {
    id: number;
    name: string;
}

interface Topic {
    id: number;
    name: string;
    category_id: number;
    category: Category;
}

export interface UseUserTopicsProps {
    maxSelections?: number;
}

// Grouped topics by category name
type TopicMap = Record<string, Topic[]>;

export default function useUserTopics({ maxSelections = 15 }: UseUserTopicsProps = {}) {
    const router = useRouter();
    const [topicCategories, setTopicCategories] = useState<TopicMap>({});
    const [loadingTopic, setLoadingTopic] = useState(true);
    const [selectedTopics, setSelectedTopics] = useState<Topic[]>([]);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errors, setErrors] = useState({ general: "" });
    const [searchTerm, setSearchTerm] = useState("");
    const [expandedCategories, setExpandedCategories] = useState<string[]>([]);

    useEffect(() => {
        getUserTopics()
            .then((res) => {
                setTopicCategories(res.data);
                setExpandedCategories(Object.keys(res.data));
            })
            .catch((err) => {
                setErrors(err);
            })
            .finally(() => setLoadingTopic(false));
    }, []);

    const allTopics = useMemo(() => {
        return Object.values(topicCategories).flat();
    }, [topicCategories]);

    const filteredCategories = useMemo(() => {
        if (!searchTerm) {
            return Object.entries(topicCategories).reduce((acc, [category, topics]) => {
                const available = topics.filter((i) => !selectedTopics.includes(i));
                if (available.length > 0) {
                    acc[category] = available;
                }
                return acc;
            }, {} as TopicMap);
        }

        return Object.entries(topicCategories).reduce((acc, [category, topics]) => {
            const matches = topics.filter(
                (i) =>
                    i.name.toLowerCase().includes(searchTerm.toLowerCase()) &&
                    !selectedTopics.includes(i)
            );
            if (matches.length > 0) {
                acc[category] = matches;
            }
            return acc;
        }, {} as TopicMap);
    }, [searchTerm, selectedTopics, topicCategories]);

    const handleAddTopic = (topic: Topic) => {
        if (selectedTopics.length >= maxSelections) return;

        const alreadySelected = selectedTopics.some(
            (item) => item.id === topic.id
        );

        if (!alreadySelected) {
            setSelectedTopics([...selectedTopics, topic]);
        }
    };

    const handleRemoveTopic = (topicId: number) => {
        setSelectedTopics((prev) =>
            prev.filter((item) => item.id !== topicId)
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
        setExpandedCategories(Object.keys(topicCategories));
    };

    const handleAccordionChange = (category: string) => (
        _event: React.SyntheticEvent,
        isExpanded: boolean
    ) => {
        setExpandedCategories((prev) =>
            isExpanded ? [...new Set([...prev, category])] : prev.filter((c) => c !== category)
        );
    };

    const submitTopics = () => {
        const formattedTopics = selectedTopics.map((topic: Topic) => ({
            id: topic.id,
            category_id: topic.category_id,
        }));
        setIsSubmitting(true);
        submitUserTopics({ topics: formattedTopics })
            .then((res) => {
                router.refresh();
            })
            .catch((err) => {
                setErrors(err);
            })
            .finally(() => {
                setIsSubmitting(false);
            });
    };

    return {
        loadingTopic,
        selectedTopics,
        setSelectedTopics,
        searchTerm,
        setSearchTerm,
        expandedCategories,
        setExpandedCategories,
        allTopics,
        filteredCategories,
        handleAddTopic,
        handleRemoveTopic,
        handleSearchChange,
        handleClearSearch,
        handleAccordionChange,
        maxSelections,
        errors,
        submitTopics,
        isSubmitting,
    };
}
