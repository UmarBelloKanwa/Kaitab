'use client';

import React, { useState, useEffect, SyntheticEvent } from 'react';
import {
    Autocomplete,
    Chip,
    TextField,
    Box,
    CircularProgress,
    Button,
    Typography
} from '@mui/material';
import ReplayIcon from '@mui/icons-material/Replay';
import IconButton from '@mui/material/IconButton';
import { getUserTopics } from "@/lib/features/user/user";

interface AddBookTopicProps {
    onChange?: (topics: SelectedTopic[]) => void;
}

interface GroupedTopic {
    id: string;
    name: string;
    category: string;
    categoryId: string;
}

interface SelectedTopic {
    name: string;
    topicId: string | null;
    category: string;
    categoryId: string | null;
    isCustom: boolean;
}

const AddBookTopic: React.FC<AddBookTopicProps> = ({ onChange }) => {
    const [inputValue, setInputValue] = useState('');
    const [selectedTopics, setSelectedTopics] = useState<SelectedTopic[]>([]);
    const [subjectOptions, setSubjectOptions] = useState<GroupedTopic[]>([]);
    const [loading, setLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);

    const fetchTopics = async () => {
        setLoading(true);
        setError(null);
        try {
            const res = await getUserTopics();
            const allTopics: GroupedTopic[] = [];
            for (const category in res.data) {
                const categoryTopics = res.data[category];
                categoryTopics.forEach((item: { id: string; name: string; categoryId: string }) => {
                    allTopics.push({
                        id: item.id,
                        name: item.name,
                        category,
                        categoryId: item.categoryId,
                    });
                });
            }
            setSubjectOptions(allTopics);
        } catch (err: unknown) {
            const error = err as { message: string };
            setError(`Failed to fetch topics, ${error?.message || "please try again"}`);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchTopics();
    }, []);

    const handleChange = (_event: SyntheticEvent, newValue: (string | GroupedTopic)[]) => {
        const updated: SelectedTopic[] = newValue.map((val) => {
            if (typeof val === 'string') {
                const match = val.match(/^Add\s+"(.+)"$/);
                const customName = match ? match[1] : val;
                return {
                    name: customName,
                    topicId: null,
                    category: 'Custom',
                    categoryId: null,
                    isCustom: true,
                };
            } else {
                return {
                    name: val.name,
                    topicId: val.id,
                    category: val.category,
                    categoryId: val.categoryId,
                    isCustom: false,
                };
            }
        });

        setSelectedTopics(updated);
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
                id: '',
                name: `Add "${state.inputValue}"`,
                category: 'Custom',
                categoryId: '',
            });
        }

        return filtered;
    };

    return (
        <Box>
            {error && (
                <Box mb={2}>
                    <Typography color="error" variant="body2">
                        {error}
                    </Typography>
                    <Button variant="outlined" size="small" onClick={fetchTopics}>
                        Retry
                    </Button>
                </Box>
            )}
            <Autocomplete
                multiple
                freeSolo
                loading={loading}
                options={subjectOptions}
                groupBy={(option) => option.category}
                getOptionLabel={(option) =>
                    typeof option === 'string' ? option : option.name
                }
                value={selectedTopics.map((topic) =>
                    topic.isCustom
                        ? `Add "${topic.name}"`
                        : {
                            id: topic.topicId!,
                            name: topic.name,
                            category: topic.category,
                            categoryId: topic.categoryId!,
                        }
                )}
                inputValue={inputValue}
                onInputChange={(_, newInputValue) => setInputValue(newInputValue)}
                onChange={handleChange}
                filterOptions={filterOptions}
                renderTags={(value: unknown[], getTagProps) =>
                    selectedTopics.map((option, index) => (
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
                        error={!!error}
                        helperText={error ? error : "Select or add topics"}
                        InputProps={{
                            ...params.InputProps,
                            endAdornment: (
                                <>
                                    {loading ? (
                                        <CircularProgress color="inherit" size={20} />
                                    ) : error ? (
                                        <IconButton
                                            onClick={fetchTopics}
                                        >
                                            <ReplayIcon fontSize="small" />
                                        </IconButton>
                                    ) : null}
                                    {params.InputProps.endAdornment}
                                </>
                            ),
                        }}
                    />
                )}
            />
        </Box>
    );
};

export default AddBookTopic;