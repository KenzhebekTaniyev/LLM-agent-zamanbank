"use client"

import Image from "next/image";
import {useEffect, useRef, useState} from "react";
import {ActionIcon, Button, Center, Group, Stack, TextInput} from "@mantine/core";
import {IconMessage, IconSend} from "@tabler/icons-react";
import clsx from "clsx";
import TypingDots from "@/app/chatbot/components/Typing";
import Link from "next/link";
import {color} from "motion-dom";
import {useSession} from "next-auth/react";
import {ask} from "@/app/api/chat.api";
import { useSearchParams } from "next/navigation"

export default function Chatbot() {
    const {data} = useSession();

    const searchParams = useSearchParams()
    console.log(searchParams)

    // const [history, setHistory] = useState<{ message: string, sender: string }[]>([
    //     {
    //         message: "Старайся увеличить доход — возьми подработку, займись фрилансом или продай вещи, которые не используешь. Лучше держать сбережения на накопительном счёте или вложить их с минимальным риском, чтобы получать проценты и ускорить накопление.",
    //         sender: "chatbot"
    //     },
    //     {
    //         message: "Мне сложно понять как многие мои ровесники уже имеют машину, квартиру :( Чувствую себя неудачником.",
    //         sender: "user"
    //     },
    //     {
    //         message: "Это очень понятное чувство — ты не один так думаешь. Сегодня в соцсетях и среди ровесников легко сравнивать себя с другими, особенно когда кто-то уже купил машину, квартиру или добился успеха. Но важно помнить: у всех разные стартовые условия — кто-то получил помощь от родителей, наследство, работает в более высокооплачиваемой сфере или просто начал раньше.",
    //         sender: "chatbot"
    //     }
    // ])
    const [history, setHistory] = useState<{ message: string, sender: string }[]>([])
    const [botTyping, setBotTyping] = useState<boolean>(false)
    const userInfo = {
        firstName: "Кенжебек",
        lastName: "Таниев",
    }
    
    const [newMessage, setNewMessage] = useState<string>("");

    const sendMessage = (message: string) => {
        setBotTyping(true);
        ask(message, data?.user?.id || 3).then((result) => {
            setHistory(prev => [...prev, {
                message: result.reply,
                sender: "chatbot"
            }])
            // setHistory(prev => [...prev, {
            //     message: "Это грустно, но у тебя есть финансовая подушка, не волнуйся. Начни поиск работы. А пока я сделаю определенные изменения в распределении денег на сбережения. Приостановливаю откладывание денег на 2 месяца чтобы ты смог восстановить свое финансовое положение.",
            //     sender: "chatbot"
            // }])
        }).finally(() => setBotTyping(false))
    }
    
    useEffect(() => {
        if (searchParams.get("from") === "optimize") {
            const message = "Оптимизируй мои расходы и предложи рекоммендации по уменьшению расходов."
            history.push({
                message: message,
                sender: "user",
            })
            sendMessage(message)
        }
        if (history.length === 0) {
            setBotTyping(true)
            setTimeout(() => {
                setBotTyping(false)
                history.push({
                    message: `Привет, ${userInfo.firstName}. Меня зовут Заман! Я твой персональный помощник в финансах.`,
                    sender: "chatbot"
                })
            }, 2000)
        }
    }, [])

    const scrollRef = useRef(null);

    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [history, botTyping]);

    return (
      <div className="[scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden">
          <div className="m-4 rounded-xl  p-3 bg-gradient-to-br from-teal-600 to-green-600 backdrop-blur-md">
              <Center>
                  <div className="font-semibold text-lg text-white">Замми</div>
              </Center>
          </div>
          <div className="flex flex-col w-full h-[78vh] p-4 overflow-hidden">
              {/* Scrollable message + typing area */}
              <div
                  className="w-full overflow-y-auto flex-1 [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden"
                  ref={scrollRef}
              >
                  {history.map((message, i) => (
                      <div
                          key={i}
                          className={clsx(
                              "w-full flex mb-2",
                              message.sender === "chatbot" ? "justify-start" : "justify-end"
                          )}
                      >
                          <div
                              className={clsx(
                                  "p-4 rounded-xl max-w-[70%] text-white break-words whitespace-pre-wrap",
                                  message.sender === "chatbot"
                                      ? "bg-gradient-to-br from-gray-500 to-slate-500 backdrop-blur-md border border-white/40"
                                      : "bg-gradient-to-br from-teal-600 to-green-600 backdrop-blur-md border border-white/40"
                              )}
                          >
                              {message.message}
                          </div>
                      </div>
                  ))}

                  {botTyping && (
                      <div className="flex justify-start mt-2">
                          <TypingDots />
                      </div>
                  )}

                  {/* 👇 Spacer to ensure content doesn’t stick to bottom edge */}
                  <div className="h-4" />
              </div>
          </div>
          <div className="fixed bottom-20 left-0 w-full mt-4 px-4">
              <div className="flex items-center gap-2 max-w-3xl mx-auto">
                  <TextInput
                      radius="xl"
                      size="lg"
                      placeholder="Напишите любой свой вопрос"
                      className="flex-1"
                      value={newMessage}
                      onChange={(event) => setNewMessage(event.currentTarget.value)}
                  />
                  <ActionIcon
                      variant="filled"
                      radius="xl"
                      aria-label="send"
                      size="xl"
                      color="green"
                      onClick={() => {
                          setHistory(prev => [...prev, {
                              message: newMessage,
                              sender: "user",
                          }])
                          sendMessage(newMessage)
                          setNewMessage("")
                      }}
                  >
                      <IconSend
                          style={{ width: '60%', height: '60%', marginBottom: '-4px' }}
                          stroke={1.5}
                      />
                  </ActionIcon>
              </div>
          </div>
      </div>
    );
}
