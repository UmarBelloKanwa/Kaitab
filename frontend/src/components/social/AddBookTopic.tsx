'use client';

import React, { useState, useEffect, useMemo, SyntheticEvent } from 'react';
import { Autocomplete, Chip, TextField, Box } from '@mui/material';
import { getUserInterests } from "@/lib/features/user/user";

interface AddBookTopicProps {
    onChange?: (topics: string[]) => void;
}

const AddBookTopic: React.FC<AddBookTopicProps> = ({ onChange }) => {
    const [inputValue, setInputValue] = useState('');
    const [selectedTopics, setSelectedTopics] = useState<string[]>([]);
    const [subjectOptions, setSubjectOptions] = useState<string[]>([]);

    useEffect(() => {
        getUserInterests()
            .then((res) => {
                // Assuming res.data is an object like: { category: [interests] }
                const allInterests: string[] = Object.values(res.data)
                    .flat()
                    .map((item: { name: string }) => item.name);
                setSubjectOptions(allInterests);
            })
            .catch((err) => {
                console.error("Failed to fetch interests", err);
            });
    }, []);

    const filterOptions = (options: string[], state: { inputValue: string }) => {
        const filtered = options.filter((option) =>
            option.toLowerCase().includes(state.inputValue.toLowerCase())
        );

        const isExisting = options.some(
            (option) => option.toLowerCase() === state.inputValue.toLowerCase()
        );

        if (state.inputValue !== '' && !isExisting) {
            filtered.push(`Add "${state.inputValue}"`);
        }

        return filtered;
    };

    const handleChange = (
        _event: SyntheticEvent,
        newValue: string[]
    ) => {
        const updated = newValue.map((val) =>
            val.startsWith('Add "') ? val.replace(/^Add\s+"(.+)"$/, '$1') : val
        );

        setSelectedTopics(updated);
        onChange?.(updated);
    };

    return (
        <Box>
            <Autocomplete
                multiple
                freeSolo
                options={subjectOptions}
                value={selectedTopics}
                inputValue={inputValue}
                onInputChange={(_event, newInputValue) => setInputValue(newInputValue)}
                onChange={handleChange}
                filterOptions={filterOptions}
                renderTags={(value: string[], getTagProps) =>
                    value.map((option: string, index: number) => (
                        <Chip
                            variant="outlined"
                            label={option}
                            {...getTagProps({ index })}
                            key={`${option}-${index}`}  // add index to key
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
