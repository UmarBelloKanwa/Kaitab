import { configureStore } from '@reduxjs/toolkit'

export const makeStore = () => {
  return configureStore({
    reducer: {
      fake: (state = { data: [] }, action: any) => {
        switch (action.type) {
          case 'FAKE_ACTION':
            return { ...state, data: action.payload };
          default:
            return state;
        }
      }
    }
  })
}

// Infer the type of makeStore
export type AppStore = ReturnType<typeof makeStore>
// Infer the `RootState` and `AppDispatch` types from the store itself
export type RootState = ReturnType<AppStore['getState']>
export type AppDispatch = AppStore['dispatch']