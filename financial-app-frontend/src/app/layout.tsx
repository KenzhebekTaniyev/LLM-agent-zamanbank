import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

import { ColorSchemeScript, MantineProvider } from '@mantine/core'

import "@mantine/core/styles.css"
import '@mantine/dates/styles.css'
import Layout from "@/app/components/Layout";
import {SessionProvider} from "next-auth/react";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Zaman Bank",
  description: "Zaman AI",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
    return (
        <html lang="en">
        <head>
            <title>Zaman Bank</title>
        </head>
        <body
            className={`${geistSans.variable} ${geistMono.variable} antialiased`}
        >
            <SessionProvider>
                <MantineProvider>
                    <Layout accessToken="">
                        {children}
                    </Layout>
                </MantineProvider>
            </SessionProvider>
        </body>
        </html>
    );
}
