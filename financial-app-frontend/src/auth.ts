import NextAuth, {DefaultSession, Session, User} from "next-auth"
import Credentials from "next-auth/providers/credentials"
import {login} from "@/app/api/auth.api"
import {DefaultJWT, JWT} from "@auth/core/jwt"

declare module "next-auth" {
    interface Session {
        user: {
            id: number,
            name: string,
        }
        accessToken: string
    }

    interface User {
        user_id: number
        name: string
        access_token: string
    }
}

declare module "@auth/core/jwt" {
    interface JWT {
        user: {
            id: number,
            name: string,
        }
        accessToken: string
    }
}

export const {auth, handlers, signIn, signOut} = NextAuth({
    providers: [
        Credentials({
            name: "credentials",
            id: "default",
            credentials: {
                username: {label: "username", type: "text"},
                password: {label: "password", type: "password"},
            },
            async authorize(credentials) {
                return await login(credentials)
            },
        }),
    ],
    debug: process.env.NODE_ENV === "development",
    session: {
        maxAge: 60 * 60,
    },
    pages: {
        signIn: "/login",
    },
    secret: "secret",
    callbacks: {
        async jwt({token, user}: { token: JWT, user: User }) {
            if (user) {
                token = {
                    accessToken: "",
                    user: {
                        id: user.user_id,
                        name: user.name,
                    }
                }
            }
            return token
        },
        async session({session, token}: { session: Session, token: JWT }) {
            session.user = token.user
            session.accessToken = token.accessToken
            return session
        },
    },
})