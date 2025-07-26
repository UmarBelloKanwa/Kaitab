'use client';

import React, { useState, useEffect, SyntheticEvent } from 'react';
import {
    Autocomplete,
    Chip,
    TextField,
    Box,
    CircularProgress
} from '@mui/material';
import { getUserInterests } from "@/lib/features/user/user";

interface AddBookTopicProps {
    onChange?: (topics: string[]) => void;
}

interface GroupedTopic {
    category: string;
    name: string;
}

const AddBookTopic: React.FC<AddBookTopicProps> = ({ onChange }) => {
    const [inputValue, setInputValue] = useState('');
    const [selectedTopics, setSelectedTopics] = useState<string[]>([]);
    const [subjectOptions, setSubjectOptions] = useState<GroupedTopic[]>([]);
    const [loading, setLoading] = useState<boolean>(false);

    useEffect(() => {
        setLoading(true);
        getUserInterests()
            .then((res) => {
                const interests: GroupedTopic[] = [];
                for (const category in res.data) {
                    const topics = res.data[category];
                    topics.forEach((item: { name: string }) => {
                        interests.push({
                            category,
                            name: item.name,
                        });
                    });
                }
                setSubjectOptions(interests);
            })
            .catch((err) => {
                console.error("Failed to fetch interests", err);
            })
            .finally(() => setLoading(false));
    }, []);

    const handleChange = (_event: SyntheticEvent, newValue: (string | GroupedTopic)[]) => {
        const updated = newValue.map((val) => {
            if (typeof val === 'string') {
                // Handle custom added strings like: Add "New Topic"
                if (val.startsWith('Add "')) {
                    return val.replace(/^Add\s+"(.+)"$/, '$1');
                }
                return val;
            } else {
                return val.name;
            }
        });

        setSelectedTopics(updated);
        console.log(updated);
        onChange?.(updated);
    };


    const filterOptions = (options: GroupedTopic[], state: { inputValue: string }) => {
        const filtered = options.filter((option) =>
            option.name.toLowerCase().includes(state.inputValue.toLowerCase())
        );

        const isExisting = options.some(
            (option) => option.name.toLowerCase() === state.inputValue.toLowerCase()
        );

        if (state.inputValue !== '' && !isExisting) {
            filtered.push({
                name: `Add "${state.inputValue}"`,
                category: "Custom",
            });
        }

        return filtered;
    };

    return (
        <Box>
            <Autocomplete
                multiple
                freeSolo
                loading={loading}
                options={subjectOptions}
                groupBy={(option) => option.category}
                getOptionLabel={(option) =>
                    typeof option === 'string' ? option : option.name
                }
                value={selectedTopics.map((topic) => ({
                    name: topic,
                    category: subjectOptions.find(o => o.name === topic)?.category || "Custom"
                }))}
                inputValue={inputValue}
                onInputChange={(_event, newInputValue) => setInputValue(newInputValue)}
                onChange={handleChange}
                filterOptions={filterOptions}
                renderTags={(value: GroupedTopic[], getTagProps) =>
                    value.map((option: GroupedTopic, index: number) => (
                        <Chip
                            variant="outlined"
                            label={option.name}
                            {...getTagProps({ index })}
                            key={`${option.name}-${index}`}
                        />
                    ))
                }
                renderInput={(params) => (
                    <TextField
                        {...params}
                        placeholder="Type or select a topic"
                        variant="outlined"
                    />
                )}
            />
        </Box>
    );
};

export default AddBookTopic;