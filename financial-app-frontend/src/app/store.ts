"use client";

import {create, StateCreator} from "zustand"

import {format} from "date-fns"

type State = {
    loading: boolean,
    // Actions
    initAppData: (accessToken: string) => Promise<void>;
}

const appStore: StateCreator<State> = (set, get) => ({
    loading: false,

    initAppData: async (accessToken: string) => {
        set({ loading: true });

        try {

            set({
                });
        } catch (error) {
            console.error("Failed to init app data", error);
        } finally {
            set({ loading: false });
        }
    },
})

export const useAppStore = create<State>()(appStore)
