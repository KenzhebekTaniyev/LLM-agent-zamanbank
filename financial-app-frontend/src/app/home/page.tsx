"use client"

import React from "react"
import {useSession} from "next-auth/react";

const Home = () => {
    const {data} = useSession()
    return (
        <div className="w-full  h-full flex flex-col justify-center">
            Привет, Юзер {data.user.id}
        </div>
    )
}

export default Home
