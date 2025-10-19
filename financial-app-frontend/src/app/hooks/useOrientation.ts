"use client"

import { useEffect, useState } from "react"

export function useOrientation() {
    const [isPortrait, setIsPortrait] = useState(false)

    useEffect(() => {
        const update = () => {
            setIsPortrait(window.matchMedia("(orientation: portrait)").matches)
        }

        update()
        window.addEventListener("resize", update)
        return () => window.removeEventListener("resize", update)
    }, [])

    return isPortrait
}
