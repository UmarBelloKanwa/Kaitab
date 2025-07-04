import { createSlice } from "@reduxjs/toolkit";

// Initial state for the auth slice
const initialState = {
  isAuthenticated: false,
  user: null,
  token: null,
  isLoading: false,
};

// Creating the auth slice
const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    // Login reducer
    login: (state, action) => {
      state.isAuthenticated = true;
      state.user = action.payload.user;
      state.token = action.payload.token;
      state.isLoading = false;
    },

    // Logout reducer
    logout: (state) => {
      state.isAuthenticated = false;
      state.user = null;
      state.token = null;
      state.isLoading = false; // ensure loading is reset
    },

    // Set loading state
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    }
  }
});

// Exporting actions and reducer
export const { login, logout, setLoading } = authSlice.actions;
export default authSlice.reducer;