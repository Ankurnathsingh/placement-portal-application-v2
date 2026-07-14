<template>

    <div class="d-flex align-items-center justify-content-center min-vh-100 bg-light">

        <div class="card shadow-sm" style="width: 100%; max-width: 400px;">

            <div class="card-body p-4">

                <h2 class="signin-title text-center mb-3">Sign in</h2>


                <p class="text-center text-muted mb-4">Sign in with your email here.</p>


                <p v-if="errorMessage" class="text-danger mb-3">{{ errorMessage }}</p>


                <form @submit.prevent="signin">

                    <div class="mb-3">
                        <input v-model="email" type="email" class="form-control" placeholder="Email" required>
                    </div>

                    <div class="mb-3">
                        <input v-model="password" type="password" class="form-control" placeholder="Password" required>
                    </div>


                    <button type="submit" class="btn btn-primary w-100 mb-3"> Sign in </button>
                </form>


                <p class="text-center text-muted mb-2" style="font-size: 12px;">
                    By continuing, you agree to our Terms of Service.
                    Read our Privacy Policy.
                </p>


                <RouterLink v-if="role !== 'admin'" :to="`/signup/${role}`" class="d-block text-center text-primary" style="font-size: 14px;">
                    Don't have an account? Sign up
                </RouterLink>

            </div>
        </div>
    </div>
</template>


<script>
import api from "../services/api"

export default {
    name: "SigninPage",
    data() {
        return {
            email: "",
            password: "",
            errorMessage: ""
        }
    },

    computed: {
        role() {
            return this.$route.params.role
        }
    },

    methods: {
        async signin() {
            this.errorMessage = ""
            try {

                const response = await api.post( "http://127.0.0.1:5000/signin",
                    {
                        email: this.email,
                        password: this.password,
                        role: this.role
                    }
                )

                localStorage.setItem("access_token", response.data.access_token)

                localStorage.setItem("role",response.data.role)

                //console.log(response.data.access_token)
                //console.log(response.data.role)
                this.$router.push(`/${response.data.role}/dashboard`)

            }

            catch (error) {
                this.errorMessage = error.response?.data?.message || "Login failed"
            }
        }
    }
}
</script>


<style scoped>

.signin-title {
    font-size: 37px;
    font-weight: 700;
    color: #000;
}

</style>