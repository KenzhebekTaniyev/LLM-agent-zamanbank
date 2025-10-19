"use client"

import React from "react"
import {Center, Container, Stack, Title} from "@mantine/core"
import AuthForm from "./components/AuthForm"
import {signIn} from "next-auth/react"
import Image from "next/image"

const Login = () => {

    const login = (values: any) => {
        signIn("default", {
            ...values,
            redirectTo: "/home",
        })
    }

    return (
        <div className="w-full h-[100dvh] flex flex-col justify-center">
            <Center>
                <Stack>
                    <Center>
                        <div className="flex w-full h-10 justify-center items-center text-2xl font-bold">
                            Zaman AI
                        </div>
                    </Center>
                    <div className="min-w-[280px] md:min-w-[320px] lg:min-w-[380px]">
                        <AuthForm onFormSubmit={login} className="mt-4"/>
                    </div>
                </Stack>
            </Center>
        </div>
    )
}

export default Login
