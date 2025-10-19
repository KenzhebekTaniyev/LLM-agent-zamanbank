import axios from 'axios'

const init_api = () => {
    const isServer = typeof window === 'undefined'
    return axios.create({
        baseURL: isServer
            ? "http://10.110.106.30:8000/"
            : "http://10.110.106.30:8000/"
    })
}

export default init_api