"use client"

import React, {useEffect, useState} from "react";
import {
    Button,
    Progress,
    Radio,
    TextInput,
    NumberInput,
    Paper,
    Title,
    Text,
    Group,
    Center, Textarea,
} from "@mantine/core";
import { motion, AnimatePresence } from "framer-motion";
import {ask} from "@/app/api/chat.api";
import {useSession} from "next-auth/react";

// 🧩 Define Question Types
type QuestionType = "mcq" | "text" | "number" | "welcome";

interface BaseQuestion {
    type: QuestionType;
    question?: string;
    section?: string;
}

interface MCQQuestion extends BaseQuestion {
    type: "mcq";
    options: string[];
}

interface TextQuestion extends BaseQuestion {
    type: "text";
}

interface NumberQuestion extends BaseQuestion {
    type: "number";
    placeholder?: string;
}

interface WelcomeStep extends BaseQuestion {
    type: "welcome";
    title: string;
    description: string;
}

type Question = MCQQuestion | TextQuestion | NumberQuestion | WelcomeStep;

// 🧭 Question Flow
const questions: Question[] = [
    {
        type: "welcome",
        title: "👋 Привет! Меня зовут Замми - твой финансовый друг и советник.",
        description:
            "",
    },
    {
        type: "mcq",
        section: "Давай узнаем про твое финансовое положение.",
        question: "Как бы ты описал(а) свои отношения с деньгами?",
        options: [
            "Всё стабильно, хочу просто оптимизировать",
            "В целом нормально, но хочу копить больше",
            "Живу от зарплаты до зарплаты",
            "Есть долги или нестабильный доход"
        ],
    },
    {
        type: "text",
        section: "Давай поговорим про твой источник дохода",
        question: "Расскажи немного о своём доходе — чем ты занимаешься?",
    },
    {
        type: "mcq",
        section: "Давай поговорим про твой источник дохода",
        question: "Основной источник дохода:",
        options: [
            "Постоянная работа",
            "Фриланс / контракты",
            "Собственный бизнес",
            "Учусь / живу на поддержку семьи",
            "Другое"
        ]
    },
    {
        type: "number",
        section: "Давай поговорим про твой источник дохода",
        question: "Примерно сколько у тебя выходит в месяц ‘чистыми’?",
        placeholder: "Напишите ваш доход в тенге",
    },
    {
        type: "mcq",
        section: "Давай поговорим про твой источник дохода",
        question: "Когда ты обычно получаешь доход?",
        options: [
            "1 раз в месяц",
            "2 раза в месяц",
            "Каждую неделю",
            "Нерегулярно"
        ]
    },
    {
        type: "mcq",
        section: "Теперь давай посмотрим, куда в основном уходят твои деньги.",
        question: "На что у тебя уходит больше всего денег за месяц? Выбери 2–3 категории.",
        options: [
            "Жильё и коммунальные услуги",
            "Еда и напитки",
            "Транспорт",
            "Покупки и личные расходы",
            "Развлечения и досуг",
            "Путешествия и отдых",
            "Финансовые обязательства (кредиты, долги)"
        ]
    },
    {
        type: "text",
        section: "Теперь давай посмотрим, куда в основном уходят твои деньги.",
        question: "Какие траты ты хотел(а) бы сократить или контролировать лучше всего?",
    },
    {
        type: "text",
        section: "А теперь самое интересное — чего ты хочешь достичь с деньгами?",
        question: "Если бы деньги не были проблемой, чего бы ты хотел(а) добиться за ближайшие 2–5 лет?",
    },
    {
        type: "mcq",
        section: "А теперь самое интересное — чего ты хочешь достичь с деньгами?",
        question: "Какие цели тебе ближе сейчас?",
        options: [
            "Создать подушку безопасности",
            "Накопить на путешествие",
            "Купить машину",
            "Купить жильё",
            "Погасить долги",
            "Начать инвестировать"
        ]
    },
    {
        type: "text",
        section: "А теперь самое интересное — чего ты хочешь достичь с деньгами?",
        question: "Есть ли конкретная цель или дата? Например: ‘Поездка в Японию летом 2026’, ‘Первый взнос на квартиру’.",
    },
    {
        type: "text",
        section: "А в целом, что тебе мешает в финансовых решениях?",
        question: "Что чаще всего мешает тебе откладывать деньги?",
    },
    {
        type: "text",
        section: "А в целом, что тебе мешает в финансовых решениях?",
        question: "Если бы я мог помочь тебе улучшить одну вещь в финансах уже в этом месяце — что бы это было?",
    },
];

const OnboardingFlow: React.FC = () => {
    const [step, setStep] = useState<number>(0);
    const [answers, setAnswers] = useState<Record<string, string | number>>({});
    const [textValue, setTextValue] = useState<string>("");
    const [numberValue, setNumberValue] = useState<number | string>("");

    const {data} = useSession();

    const totalSteps = questions.length;
    const current = questions[step];
    const progress = ((step + 1) / totalSteps) * 100;
    const isComplete = step >= totalSteps;

    // 🧭 Navigation
    const handleNext = () => {
        if (current.type === "text" && !textValue.trim()) return;
        if (current.type === "number" && numberValue === "") return;

        if (current.type === "text") {
            setAnswers((prev) => ({ ...prev, [current.question || ""]: textValue.trim() }));
            setTextValue("");
        }

        if (current.type === "number") {
            setAnswers((prev) => ({ ...prev, [current.question || ""]: Number(numberValue) }));
            setNumberValue("");
        }

        setStep((prev) => prev + 1);
    };

    const handleAnswer = (question: string, value: string) => {
        setAnswers((prev) => ({ ...prev, [question]: value }));
        setTimeout(() => setStep((prev) => prev + 1), 250);
    };

    const handleBack = () => {
        if (step > 0) setStep((prev) => prev - 1);
    };

    const [formingPortait, setFormingPortait] = useState<boolean>(false);
    const [portrait, setPortrait] = useState<string>("");
    const formPortrait = () => {
        setFormingPortait(true);
        ask(
            `Опиши портрет клиента и создай изначальные накопительные счета на основе ответов на эти вопросы: ${answers}. Сам пойми назавания счетов, целей и примерные суммы из контекста. Не справшивай повторно о деталях.`,
            data?.user?.id || 3
        ).then((result) => {
            console.log(result.reply);
            setPortrait(prev => result.reply)
        }).finally(() => setFormingPortait(false));
    };

    return (
        <div className="onboarding">
            <div className="m-4 mb-15 rounded-xl  p-3 bg-gradient-to-br from-teal-600 to-green-600 backdrop-blur-md">
                <Center>
                    <div className="font-semibold text-lg text-white">Замми</div>
                </Center>
            </div>
            <div className="">
                {/* SECTION NAME */}
                {current?.section && (
                    <Text c="dimmed" size="xl" mb="xs" fw={700} ta="center">
                        {current.section}
                    </Text>
                )}
            </div>
            <Center className="min-h-full  p-4">
                <Paper shadow="md" radius="lg" p="xl" className="w-full max-w-lg">
                {!isComplete ? (
                    <>
                        <Progress
                            value={progress}
                            color="green"
                            size="sm"
                            radius="xl"
                            mb="xl"
                        />

                        <AnimatePresence mode="wait">
                            <motion.div
                                key={step}
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                exit={{ opacity: 0, y: -20 }}
                                transition={{ duration: 0.3 }}
                            >

                                {/* 🏁 Welcome Step */}
                                {current.type === "welcome" && (
                                    <div>
                                        <Title order={2} mb="sm">
                                            {current.title}
                                        </Title>
                                        <Text mb="lg" c="dimmed">
                                            {current.description}
                                        </Text>
                                        <Group justify="flex-end">
                                            <Button color="green" radius="md" onClick={handleNext}>
                                                Начнем!
                                            </Button>
                                        </Group>
                                    </div>
                                )}

                                {/* 💬 MCQ */}
                                {current.type === "mcq" && (
                                    <>
                                        <Title order={3} mb="lg">
                                            {current.question}
                                        </Title>
                                        <Radio.Group
                                            value={(answers[step] as string) || ""}
                                            onChange={answer => handleAnswer(current.question || "", answer)}
                                        >
                                            {current.options.map((opt, i) => (
                                                <Radio
                                                    key={i}
                                                    value={opt}
                                                    label={opt}
                                                    size="md"
                                                    className="mb-2"
                                                />
                                            ))}
                                        </Radio.Group>
                                    </>
                                )}

                                {/* 📝 TEXT */}
                                {current.type === "text" && (
                                    <>
                                        <Title order={3} mb="lg">
                                            {current.question}
                                        </Title>
                                        <Textarea
                                            placeholder="Напишите свой ответ здесь..."
                                            value={textValue}
                                            onChange={(e) => setTextValue(e.currentTarget.value)}
                                            radius="md"
                                            size="md"
                                            rows={8}
                                            mb="md"
                                        />
                                        <Group justify="space-between">
                                            <Button variant="light" onClick={handleBack}>
                                                Назад
                                            </Button>
                                            <Button color="green" radius="md" onClick={handleNext}>
                                                Дальше
                                            </Button>
                                        </Group>
                                    </>
                                )}

                                {/* 🔢 NUMBER */}
                                {current.type === "number" && (
                                    <>
                                        <Title order={3} mb="lg">
                                            {current.question}
                                        </Title>
                                        <NumberInput
                                            placeholder={current.placeholder}
                                            value={numberValue}
                                            onChange={setNumberValue}
                                            radius="md"
                                            size="md"
                                            mb="md"
                                        />
                                        <Group justify="space-between">
                                            <Button variant="light" onClick={handleBack}>
                                                Назад
                                            </Button>
                                            <Button color="green" radius="md" onClick={handleNext}>
                                                Дальше
                                            </Button>
                                        </Group>
                                    </>
                                )}
                            </motion.div>
                        </AnimatePresence>
                    </>
                ) : (
                    <motion.div
                        initial={{ opacity: 0, scale: 0.9 }}
                        animate={{ opacity: 1, scale: 1 }}
                        transition={{ duration: 0.4 }}
                    >
                        <Title order={2} mb="sm">
                            🎉 Отлично! Ты готов начать путь к финансовой свободе!
                        </Title>
                        <Text mb="lg" c="dimmed">
                            Это то что я понял и мои рекоммендации на основе твоих ответов:
                        </Text>
                        <div className="space-y-2">
                            {portrait === "" ? "Думаю, секунду..." : portrait}
                        </div>
                        <Center mt="xl">
                            <Button color="green" radius="md" onClick={() => {
                                formPortrait()
                            }}>
                                Завершить
                            </Button>
                        </Center>
                    </motion.div>
                )}
            </Paper>
            </Center>
        </div>
    );
};

export default OnboardingFlow;
