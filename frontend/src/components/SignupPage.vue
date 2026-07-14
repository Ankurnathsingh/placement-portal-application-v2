<template>

    <div class="d-flex align-items-center justify-content-center min-vh-100 bg-light py-4">
        <div class="card shadow-sm" style="width: 100%; max-width: 400px;">

            <div class="card-body p-4">
                <h2 class="signup-title text-center mb-3">Sign up</h2>

                <p class="text-center text-muted mb-4">Create a free account with your email here.</p>

                <p v-if="errorMessage" class="text-danger mb-3">{{ errorMessage }}</p>

                <p v-if="successMessage" class="text-success mb-3">{{ successMessage }}</p>


                <form @submit.prevent="signup">
                    <div class="mb-3">
                        <input v-model="fullName" type="text" class="form-control" placeholder="Full Name" required>
                    </div>

                    <div class="mb-3">
                        <input v-model="email" type="email" class="form-control" placeholder="Email" required>
                    </div> 

                    <div class="mb-3">
                        <input v-model="password" type="password" class="form-control" placeholder="Password" required>
                    </div>

                    <template v-if="role === 'company'">

                        <div class="mb-3">
                            <input v-model="website" type="url" class="form-control" placeholder="Website" required>
                        </div>

                        <div class="mb-3">
                            <input v-model="address" type="text" class="form-control" placeholder="Address" required>
                        </div>

                        <div class="mb-3">
                            <textarea v-model="description" class="form-control" placeholder="Brief Description" required></textarea>
                        </div>

                    </template>


                    <template v-else>

                        <div class="mb-3">
                            <input v-model="rollNo" type="text" class="form-control" placeholder="Roll Number" required>
                        </div>

                        <div class="mb-3">
                            <input v-model="department" type="text" class="form-control" placeholder="Department" required>
                        </div>

                        <div class="mb-3">
                            <input v-model="cgpa" type="number" step="0.01" class="form-control" placeholder="CGPA" required>
                        </div>

                        <div class="mb-3">
                            <div class="input-group">
                                <label class="btn btn-outline-primary mb-0">
                                    Upload Resume
                                    <input type="file" required hidden @change="selectResume">
                                </label>

                                <span class="form-control">{{ resumeName || "No file selected" }}</span>
                            </div>
                        </div>
                    </template>

                    <button type="submit" class="btn btn-primary w-100 mb-3">
                        Create your free account
                    </button>

                </form>

                <p class="text-center text-muted mb-2" style="font-size: 12px;">
                    By continuing, you agree to our Terms of Service.
                    Read our Privacy Policy.
                </p>

                <RouterLink :to="`/signin/${role}`"  class="d-block text-center text-primary"  style="font-size: 14px;">
                    Already have an account? Sign in
                </RouterLink>

            </div>
        </div>
    </div>
</template>

<script>
import api from "../services/api"

export default {
    name: "SignupPage",

    data() {
        return {
            fullName: "",
            email: "",
            password: "",
            website: "",
            address: "",
            description: "",
            rollNo: "",
            department: "",
            cgpa: "",
            resume: null,
            resumeName: "",
            errorMessage: "",
            successMessage: ""
        }
    },

    computed: {
        role() {
            return this.$route.params.role
        }
    },

    methods: {
        selectResume(event) {
            this.resume = event.target.files[0]
            if (this.resume) {
                this.resumeName = this.resume.name
            }
        },

        async signup() {
            this.errorMessage = ""
            this.successMessage = ""
            const formData = new FormData()

            formData.append( "role",this.role)
            formData.append( "full_name",this.fullName)
            formData.append( "email", this.email)
            formData.append( "password",this.password)

            if (this.role === "company") {
                formData.append( "website", this.website)
                formData.append( "address",this.address)
                formData.append( "description",this.description)
            }

            else {
                formData.append("roll_no",this.rollNo)
                formData.append("department",this.department)
                formData.append("cgpa",this.cgpa)
                formData.append("resume",this.resume)
            }

            try {
                const response = await api.post("http://127.0.0.1:5000/signup", formData)

                this.successMessage =response.data.message

                setTimeout(() => {
                    this.$router.push( `/signin/${this.role}`
                    )
                }, 1000)
            }

            catch (error) {
                this.errorMessage = error.response?.data?.message || "Registration failed"
            }
        }
    }
}
</script>


<style scoped>

.signup-title {
    font-size: 37px;
    font-weight: 700;
    color: #000;
}

</style>