import { useState, useMemo } from "react";

// Interests organized by categories
export const interestCategories = {
    "Technology & Programming": [
        "Technology",
        "Programming",
        "Web Development",
        "Mobile Development",
        "Artificial Intelligence",
        "Machine Learning",
        "Data Science",
        "Cybersecurity",
        "Software Engineering",
        "Cloud Computing",
        "DevOps",
        "Blockchain",
    ],
    "Arts & Creativity": [
        "Photography",
        "Art",
        "Painting",
        "Drawing",
        "Writing",
        "Literature",
        "Design",
        "Architecture",
        "Interior Design",
        "Fashion",
        "Crafts",
        "DIY",
    ],
    "Sports & Fitness": [
        "Fitness",
        "Yoga",
        "Running",
        "Sports",
        "Football",
        "Basketball",
        "Tennis",
        "Swimming",
        "Hiking",
        "Cycling",
        "Martial Arts",
        "Rock Climbing",
    ],
    "Music & Entertainment": [
        "Music",
        "Guitar",
        "Piano",
        "Singing",
        "Dancing",
        "Movies",
        "Gaming",
        "Theater",
        "Comedy",
        "Podcasts",
        "Streaming",
        "Board Games",
    ],
    "Travel & Nature": [
        "Travel",
        "Camping",
        "Nature",
        "Gardening",
        "Wildlife",
        "Adventure",
        "Backpacking",
        "Road Trips",
        "Cultural Exploration",
        "Food Tourism",
        "Eco Tourism",
    ],
    "Business & Finance": [
        "Entrepreneurship",
        "Business",
        "Marketing",
        "Finance",
        "Investment",
        "Real Estate",
        "Startups",
        "Leadership",
        "Networking",
        "E-commerce",
        "Consulting",
    ],
    "Health & Wellness": [
        "Health",
        "Nutrition",
        "Meditation",
        "Mindfulness",
        "Mental Health",
        "Wellness",
        "Alternative Medicine",
        "Therapy",
        "Self Care",
        "Life Coaching",
    ],
    "Education & Learning": [
        "Education",
        "Teaching",
        "Learning",
        "Languages",
        "History",
        "Science",
        "Physics",
        "Chemistry",
        "Biology",
        "Mathematics",
        "Psychology",
        "Philosophy",
    ],
    "Food & Cooking": [
        "Cooking",
        "Baking",
        "Food",
        "Wine",
        "Coffee",
        "Vegetarian",
        "Vegan",
        "International Cuisine",
        "Food Photography",
        "Restaurant Reviews",
    ],
    "Lifestyle & Hobbies": [
        "Reading",
        "Books",
        "Pets",
        "Collecting",
        "Volunteering",
        "Community Service",
        "Home Improvement",
        "Minimalism",
        "Sustainability",
        "Personal Development",
    ],
};

export interface UseUserInterestsProps {
    maxSelections?: number;
}

export default function useUserInterests({ maxSelections = 15 }: UseUserInterestsProps = {}) {
    const [selectedInterests, setSelectedInterests] = useState<string[]>([]);
    const [searchTerm, setSearchTerm] = useState("");
    const [expandedCategories, setExpandedCategories] = useState<string[]>(Object.keys(interestCategories));

    // Get all interests as a flat array
    const allInterests = useMemo(() => {
        return Object.values(interestCategories).flat();
    }, []);

    // Filter categories and interests based on search term
    const filteredCategories = useMemo(() => {
        if (!searchTerm) {
            // Return all categories with their interests (excluding selected ones)
            return Object.entries(interestCategories).reduce(
                (acc, [category, interests]) => {
                    const availableInterests = interests.filter((interest) => !selectedInterests.includes(interest));
                    if (availableInterests.length > 0) {
                        acc[category] = availableInterests;
                    }
                    return acc;
                },
                {} as Record<string, string[]>,
            );
        }
        // Filter based on search term
        return Object.entries(interestCategories).reduce(
            (acc, [category, interests]) => {
                const matchingInterests = interests.filter(
                    (interest) =>
                        interest.toLowerCase().includes(searchTerm.toLowerCase()) && !selectedInterests.includes(interest),
                );
                if (matchingInterests.length > 0) {
                    acc[category] = matchingInterests;
                }
                return acc;
            },
            {} as Record<string, string[]>,
        );
    }, [searchTerm, selectedInterests]);

    // Handle adding an interest
    const handleAddInterest = (interest: string) => {
        if (selectedInterests.length >= maxSelections) return;
        const newInterests = [...selectedInterests, interest];
        setSelectedInterests(newInterests);
    };

    // Handle removing an interest
    const handleRemoveInterest = (interest: string) => {
        const newInterests = selectedInterests.filter((item) => item !== interest);
        setSelectedInterests(newInterests);
    };

    // Handle search input change
    const handleSearchChange = (event: React.ChangeEvent<HTMLInputElement>) => {
        setSearchTerm(event.target.value);
        // Expand all categories when searching
        if (event.target.value) {
            setExpandedCategories(Object.keys(filteredCategories));
        }
    };

    // Clear search
    const handleClearSearch = () => {
        setSearchTerm("");
        setExpandedCategories(Object.keys(interestCategories));
    };

    // Handle accordion expansion
    const handleAccordionChange = (category: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
        setExpandedCategories((prev) => (isExpanded ? [...prev, category] : prev.filter((cat) => cat !== category)));
    };

    return {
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
    };
}
