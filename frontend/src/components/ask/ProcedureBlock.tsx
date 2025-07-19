"use client";

import React from "react";
import { Box, Typography, List, ListItem, ListItemText } from "@mui/material";

export default function ProcedureBlock() {
  return (
    <Box sx={{ px: 4, py: 3 }}>
      <Typography
        variant="h6"
        color="primary"
        fontWeight={900}
        gutterBottom
      >
        Procedure
      </Typography>

      <List sx={{ listStyleType: 'decimal', pl: 3 }}>
        <ListItem sx={{ display: 'list-item', pl: 1 }}>
          <ListItemText
            primary={
              <Typography variant="body2">
                Identify how much <strong>mass</strong> the object has.
              </Typography>
            }
          />
        </ListItem>

        <ListItem sx={{ display: 'list-item', pl: 1 }}>
          <ListItemText
            primary={
              <Typography variant="body2">
                Identify how much <strong>force</strong> is being applied to it.
              </Typography>
            }
          />
        </ListItem>

        <ListItem sx={{ display: 'list-item', pl: 1 }}>
          <ListItemText
            primary={
              <Typography variant="body2">
                Ask: Is the object <strong>light</strong> or <strong>heavy</strong> compared to the force?
              </Typography>
            }
          />
        </ListItem>

        <ListItem sx={{ display: 'list-item', pl: 1 }}>
          <ListItemText
            primary={
              <>
                <Typography variant="body2">
                  Understand that:
                </Typography>
                <Typography variant="body2" sx={{ pl: 2 }}>
                  – Heavier objects accelerate <strong>less</strong> with the same force.
                  <br />
                  – Lighter objects accelerate <strong>more</strong> with the same force.
                </Typography>
              </>
            }
          />
        </ListItem>

        <ListItem sx={{ display: 'list-item', pl: 1 }}>
          <ListItemText
            primary={
              <>
                <Typography variant="body2">
                  Conclude that:
                </Typography>
                <Typography variant="body2" sx={{ pl: 2 }}>
                  – The <strong>truck</strong> is harder to move because it has more mass.
                  <br />
                  – The <strong>bicycle</strong> is easier to move because it has less mass.
                </Typography>
              </>
            }
          />
        </ListItem>
      </List>
    </Box>
  );
}
