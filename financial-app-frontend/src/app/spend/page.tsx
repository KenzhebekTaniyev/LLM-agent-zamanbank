"use client"

import React from "react";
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
import {IconBurger, IconDeviceGamepad2} from "@tabler/icons-react";

const budget = {
    total: 30000,
    remaining: 30000,
    daysLeft: 7,
    perDay: 4334,
    incoming: 0,
    outgoing: 0,
};

const categories = [
    { name: "Еда и напитки", amount: 0, icon: IconBurger },
    { name: "Развлечения", amount: 0, icon: IconDeviceGamepad2 },
    { name: "Транспорт", amount: 0, icon: Bus },
];

export default function BudgetOverview() {
    const percentUsed = ((budget.total - budget.remaining) / budget.total) * 100;

    return (
        <div
            className="relative w-full min-h-full flex flex-col lg:flex-row items-center overflow-hidden p-4 bg-gradient-to-br from-[#C9E6F0] to-[#FEEFD5]"
        >
            <div className="flex justify-center items-center w-full lg:w-1/2">
                <div
                    className="w-full text-white bg-green-900/40 backdrop-blur-md p-4 rounded-2xl shadow-md border border-white/30 hover:bg-green-900/20 transition"
                >
                    <Text fw={700} size="xl" mb="sm">
                        Бюджет
                    </Text>
                    <Text fz="xl" fw={800} mb={-4}>
                        KZT {budget.remaining.toFixed(2)}
                    </Text>
                    <Text fz="sm" c="gray.1" mb="md">
                        Осталось из KZT {budget.total} лимита
                    </Text>

                    <Group justify="space-between" mb="xs">
                        <Text fz="sm">{budget.daysLeft} дня до конца</Text>
                        <Text fz="sm">KZT {budget.perDay} в день</Text>
                    </Group>

                    <Progress value={100 - percentUsed} color="green" size="md" radius="xl" mb="lg" />

                    <SimpleGrid cols={2} spacing="md">
                        <div className="bg-white/20 p-3 rounded-xl text-center">
                            <TrendingUp className="mx-auto mb-1 text-green-300" size={20} />
                            <Text fw={600}>KZT {budget.incoming.toFixed(2)}</Text>
                            <Text size="xs" c="gray.0">
                                Доход
                            </Text>
                        </div>
                        <div className="bg-white/20 p-3 rounded-xl text-center">
                            <TrendingDown className="mx-auto mb-1 text-red-300" size={20} />
                            <Text fw={600}>KZT {budget.outgoing.toFixed(2)}</Text>
                            <Text size="xs" c="gray.0">
                                Расход
                            </Text>
                        </div>
                    </SimpleGrid>
                </div>
            </div>

            <div className="text-white w-full  backdrop-blur-[2px] mt-6">
                <div className="font-bold text-black text-2xl mb-4">Расходы по категориям</div>
                <div className="space-y-4">
                    {categories.map((cat, i) => {
                        const Icon = cat.icon;
                        return (
                            <div
                                key={i}
                                className="flex items-center justify-between bg-green-900/40 backdrop-blur-md p-4 rounded-2xl shadow-md border border-white/30 hover:bg-green-900/20 transition"
                            >
                                <Group gap="sm">
                                    <Icon className="text-white" />
                                    <Text fw={600} c="white">
                                        {cat.name}
                                    </Text>
                                </Group>
                                <Text fw={500} c="white">
                                    KZT {cat.amount.toFixed(2)}
                                </Text>
                            </div>
                        );
                    })}
                </div>
            </div>

            <Button
                color="green"
                radius="xl"
                size="md"
                variant="gradient"
                gradient={{ from: "teal", to: "green" }}
                mt={30}
                component={Link}
                href="/chatbot?from=optimize"
            >
                Оптимизировать расходы
            </Button>
        </div>
    );
};
