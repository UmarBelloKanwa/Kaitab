"use client";

import React from "react";
import {
    Box,
    Divider,
} from "@mui/material";
import { styled } from '@mui/material/styles';
import ArrowForwardIosSharpIcon from '@mui/icons-material/ArrowForwardIosSharp';
import MuiAccordion, { AccordionProps } from '@mui/material/Accordion';
import MuiAccordionSummary, {
    AccordionSummaryProps,
    accordionSummaryClasses,
} from '@mui/material/AccordionSummary';
import MuiAccordionDetails from '@mui/material/AccordionDetails';
import Typography from '@mui/material/Typography';

const Accordion = styled((props: AccordionProps) => (
    <MuiAccordion disableGutters elevation={0} square {...props} />
))(({ theme }) => ({
    border: `1px solid ${theme.palette.divider}`,
    '&:not(:last-child)': {
        borderBottom: 0,
    },
    '&::before': {
        display: 'none',
    },
}));

const AccordionSummary = styled((props: AccordionSummaryProps) => (
    <MuiAccordionSummary
        expandIcon={<ArrowForwardIosSharpIcon sx={{ fontSize: '0.9rem' }} />}
        {...props}
    />
))(({ theme }) => ({
    backgroundColor: 'rgba(0, 0, 0, 0)',
    flexDirection: 'row-reverse',
    [`& .${accordionSummaryClasses.expandIconWrapper}.${accordionSummaryClasses.expanded}`]:
    {
        transform: 'rotate(90deg)',
    },
    [`& .${accordionSummaryClasses.content}`]: {
        marginLeft: theme.spacing(1),
    },
    ...theme.applyStyles('dark', {
        backgroundColor: 'rgba(255, 255, 255, 0)',
    }),
}));

const AccordionDetails = styled(MuiAccordionDetails)(({ theme }) => ({
    padding: theme.spacing(2),
    borderTop: '1px solid rgba(0, 0, 0, .125)',
}));


export type DiscoveryHistoryProps = {
    title: string;
    year: string;
    scientist: string;
    observation: string;
    conclusion: string;
};

export default function DiscoveryHistoryAccordion({
    title,
    year,
    scientist,
    observation,
    conclusion,
}: DiscoveryHistoryProps) {
    return (
        <Accordion
            sx={{
                mb: 2,
                borderRadius: 15,
                boxShadow: 1,
                px: 2,
                py: 0.5,
                transition: "all 0.2s ease-in-out",
                "&::before": { display: "none" }, // removes default MUI divider
            }}
        >
            <AccordionSummary sx={{
                pt: 0, pb: 0, bgcolor: "transparent", borderRadius: 5, minHeight: "auto",
                px: 0,
                py: 0.5,
                "& .MuiAccordionSummary-content": {
                    mt: 0,
                    mb: 0,
                    display: "flex",
                    alignItems: "center",
                    "::hover": {
                        bgcolor: "transparent",
                    }
                },
            }}>
                <Box>
                    <Typography
                        variant="caption"
                        color="text.secondary"
                    >
                        {title}
                    </Typography>
                </Box>
            </AccordionSummary>

            <AccordionDetails>
                <Typography variant="subtitle1" fontWeight={700} color="primary">
                    {scientist}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                    {year}
                </Typography>
                <Box>
                    <Typography
                        variant="body2"
                        fontWeight={600}
                        color="text.primary"
                        gutterBottom
                    >
                        Observation
                    </Typography>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                        {observation}
                    </Typography>

                    <Divider sx={{ my: 1 }} />

                    <Typography
                        variant="body2"
                        fontWeight={600}
                        color="text.primary"
                        gutterBottom
                    >
                        Conclusion
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                        {conclusion}
                    </Typography>
                </Box>
            </AccordionDetails>
        </Accordion>
    );
}
