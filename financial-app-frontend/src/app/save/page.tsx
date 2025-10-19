"use client"

import React, {useEffect, useState} from "react";
import {Card, Text, Group, Progress, SimpleGrid, Button} from "@mantine/core";
import {
    Wallet,
    Bus,
    CreditCard,
    Building2,
    TrendingUp,
    TrendingDown,
} from "lucide-react";
import Link from "next/link";
import {ask} from "@/app/api/chat.api";
import {useSession} from "next-auth/react";

const budget = {
    total: 500,
    remaining: 68.7,
    daysLeft: 1,
    perDay: 18.32,
    incoming: 1340,
    outgoing: 431.3,
};

const categories = [
    { name: "Счета", amount: 295.65, icon: CreditCard },
    { name: "Транспорт", amount: 54.32, icon: Bus },
    { name: "Банковские сборы", amount: 23.99, icon: Building2 },
];

export default function BudgetOverview() {
    const percentUsed = ((budget.total - budget.remaining) / budget.total) * 100;
    const {data} = useSession()
    const addDays = (days: number) => {
        const result = new Date();
        result.setDate(result.getDate() + days);
        return result;
    };
    const [savings, setSavings] = useState([
        {
            name: "Свадьба",
            target_amount: 3000000,
            current_amount: 0,
            deadline: addDays(365),
        },
        {
            name: "Дом",
            target_amount: 7000000,
            current_amount: 0,
            deadline: addDays(1000)
        },
    ]);
    const [loading, setLoading] = useState(false);
    // useEffect(() => {
    //     setLoading(true);
    //     ask(
    //         "Give me all financial goals of mine in list of json format",
    //         data?.user?.id || 3
    //     ).then((result) => {
    //         console.log(result.reply);
    //     }).finally(() => setLoading(false));
    // }, [])

    return (
        <div>
            <div
                className=" w-full min-h-full flex flex-col lg:flex-row overflow-hidden p-4 bg-gradient-to-br from-[#C9E6F0] to-[#FEEFD5]"
            >
                <div className="font-bold text-black text-2xl mb-4">Финансовые цели</div>
                <div className="flex justify-center items-center w-full gap-4">
                    {savings.map((saving, i) => {
                        const now = new Date();
                        const totalDays = Math.ceil((saving.deadline - now) / (1000 * 60 * 60 * 24));
                        const percentUsed = (saving.current_amount / saving.target_amount) * 100;
                        const percentLeft = 100 - percentUsed;
                        const amountLeft = saving.target_amount - saving.current_amount;
                        const perDay = totalDays > 0 ? Math.ceil(amountLeft / totalDays) : amountLeft;

                        return <div key={i} className="w-full text-white bg-green-900/40 backdrop-blur-md p-4 rounded-2xl shadow-md border border-white/30 hover:bg-green-900/20 transition">
                            <Text fw={700} size="xl" mb="sm">
                                {saving.name}
                            </Text>
                            <Text fz="xl" fw={800} mb={-4}>
                                KZT {saving.current_amount.toFixed(2)}
                            </Text>
                            <Text fz="sm" c="gray.1" mb="md">
                                Из KZT {saving.target_amount} собрано
                            </Text>

                            <Group justify="space-between" mb="xs">
                                <Text fz="sm">{totalDays} дней до конца</Text>
                                <Text fz="sm">KZT {perDay} в день</Text>
                            </Group>

                            <Progress value={percentUsed} color="green" size="md" radius="xl" />
                        </div>
                    })}

                </div>

            </div>
        </div>
    );
};
