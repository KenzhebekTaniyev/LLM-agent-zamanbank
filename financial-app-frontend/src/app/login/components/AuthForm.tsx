"use client"

import {Button, PasswordInput, TextInput} from "@mantine/core"
import {hasLength, useForm} from "@mantine/form"

const AuthForm = (
    {
        onFormSubmit,
        className
    }: {
        onFormSubmit: any,
        className: string
    }
) => {
    const form = useForm({
        mode: "uncontrolled",
        initialValues: {login: "", password: ""},
        validate: {
            password: hasLength({min: 3}, "Must be at least 3 characters"),
        },
    })

    return (
        <form onSubmit={form.onSubmit(onFormSubmit)}>
            <div className="flex-col">
                <TextInput
                    {...form.getInputProps("login")}
                    key={form.key("login")}
                    mt="lg"
                    placeholder="Login"
                    radius="md"
                />
                <PasswordInput
                    {...form.getInputProps("password")}
                    key={form.key("password")}
                    mt="lg"
                    placeholder="Password"
                    radius="md"
                />
                <Button
                    type="submit"
                    mt="lg"
                    fullWidth
                    variant="filled"
                    color="green"
                    radius="md"
                >
                    Log In
                </Button>
            </div>
        </form>
    )
}

export default AuthForm