"use client"

import { useOrientation } from "@/app/hooks/useOrientation"
import clsx from "clsx"
// import {useAppStore} from "@/app/store"
import {useEffect, useState} from "react"
import {allowedDisplayValues} from "next/dist/compiled/@next/font/dist/constants";
import {Button, Stack} from "@mantine/core";
import {usePathname} from "next/navigation";
import {IconBuildingBank, IconCurrencyDollar, IconHome, IconMenu, IconUserDollar} from "@tabler/icons-react";
import Link from "next/link";

const buttons = [
    {
        label: "home",
        displayName: "Home",
        icon: IconHome,
        nav: "/home"
    },
    {
        label: "save",
        displayName: "Save",
        icon: IconBuildingBank,
        nav: "/save"
    },
    {
        label: "spend",
        displayName: "Spend",
        icon: IconCurrencyDollar,
        nav: "/spend"
    },
    {
        label: "zaman",
        displayName: "Zaman",
        icon: IconUserDollar,
        nav: "/chatbot"
    }
]

function Navigation() {
    const pathname = usePathname()
    const [tab, setTab] = useState<string>("home")

    return (
        <aside className="w-full bottom-0 left-0 right-0  p-2 bg-transparent">
            <nav className="rounded-xl overflow-hidden">
                    <div className="relative">
                        <div className={clsx(
                            "flex justify-around z-50 bg-gradient-to-br from-teal-600 to-green-600 ",
                        )}>
                            {buttons.map((button) => (
                                <Button
                                    key={button.label}
                                    variant="subtle"
                                    color="white"
                                    radius={0}
                                    fullWidth
                                    justify="center"
                                    size="xl"
                                    onClick={() => {}}
                                    component={Link}
                                    href={button.nav}
                                >
                                    <Stack gap={0} justify="center" align="center">
                                        <button.icon />
                                        <div className="text-xs font-semibold">{button.displayName}</div>
                                    </Stack>
                                </Button>
                            ))}
                        </div>
                    </div>
            </nav>
        </aside>
    )
}

export default function Layout(
    {
        children,
        accessToken,
    }: {
        children: React.ReactNode,
        accessToken: string,
    }) {
    const isPortrait = useOrientation()

    // const {initAppData} = useAppStore()

    // useEffect(() => {
    //     initAppData(accessToken, companyId)
    // }, [])

    if (!isPortrait) {
        return <div className="flex h-[100dvh]">
            Please use mobile version
        </div>
    } else {
        return (
            <div className="flex flex-col h-[100dvh] bg-gradient-to-br from-[#C9E6F0] to-[#FEEFD5]">
                <main className="grow h-full overflow-auto ">
                    {children}
                </main>

                {isPortrait &&
                    <div className="">
                        <Navigation />
                    </div>
                }
            </div>
        )
    }

}
