"use client"

import { motion } from "framer-motion";
import Image from "next/image";
import {Center, Paper, Title, Text, Group, Button, Container} from "@mantine/core";
import Link from "next/link";

export default function Home() {
  return (
          <Center className="min-h-full p-4">
              <motion.div
                  initial={{ opacity: 0, y: 30 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6 }}
                  className="w-full max-w-2xl"
              >
                  <Paper shadow="md" radius="lg" p="xl" className="text-center bg-white">
                      <Title order={2} mb="md">
                          Добро пожаловать в Финансового Ассистента
                      </Title>
                      <Text size="lg" c="dimmed" mb="xl">
                          Мы поможем вам лучше понять своё финансовое положение, определить цели и сделать первые шаги к финансовой свободе.
                      </Text>

                      <Group justify="center" gap="md">
                          <Button
                              size="lg"
                              color="green"
                              radius="md"
                              component={Link}
                              href="/onboarding"
                          >
                              Пройти диагностику
                          </Button>
                          <Button
                              size="lg"
                              variant="outline"
                              color="gray"
                              radius="md"
                              component={Link}
                              href="/login"
                          >
                              Войти
                          </Button>
                      </Group>
                  </Paper>

                  <Container mt="xl" size="sm" c="dimmed">
                      <Text ta="center" size="sm">
                          Финансовый Ассистент © {new Date().getFullYear()}
                          <br />Ваш путь к финансовой уверенности начинается здесь.
                      </Text>
                  </Container>
              </motion.div>
          </Center>
  );
}
