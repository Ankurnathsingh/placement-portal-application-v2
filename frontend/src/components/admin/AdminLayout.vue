<template>

<div>
    <!-- NAVBAR -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark px-3">

        <RouterLink to="/admin/dashboard" class="navbar-brand">
            Admin Panel
        </RouterLink>

        <div class="collapse navbar-collapse">
            <ul class="navbar-nav me-auto">
                <li class="nav-item">
                    <RouterLink to="/admin/dashboard" class="nav-link" :class="{ active: active_page === 'dashboard' }"> Dashboard </RouterLink>
                </li>

                <li class="nav-item">
                    <RouterLink to="/admin/students" class="nav-link"> Students </RouterLink>
                </li>

                <li class="nav-item">
                    <RouterLink to="/admin/companies" class="nav-link"> Companies </RouterLink>
                </li>

                <li class="nav-item">
                    <RouterLink to="/admin/drives" class="nav-link"> Drives </RouterLink>
                </li>

                <li class="nav-item">
                    <RouterLink to="/admin/applications" class="nav-link"> Applications </RouterLink>
                </li>

            </ul>

            <!-- Search -->
            <form class="d-flex me-3" @submit.prevent="search">
                <input v-model="query" class="form-control me-2" placeholder="Search...">
                <select class="form-select me-2" v-model="type">
                    <option value="student"> Student </option>
                    <option value="company"> Company </option>
                </select>

                <button class="btn btn-outline-light"> Search </button>
            </form>

            <button class="btn btn-primary" @click="logout"> Logout </button>
        </div>
    </nav>

    <div class="container mt-4">
        <RouterView/>
    </div>

</div>
</template>


<script>
export default{
    data(){
        return{
            query:"",
            type:"student"
        }
    },

    methods:{
        logout(){
            localStorage.removeItem("access_token")
            localStorage.removeItem("role")
            this.$router.push("/signin/admin")
        },

        search(){
            this.$router.push({
                path:"/admin/search",
                query:{
                    type:this.type,
                    query:this.query
                }
            })
        }
    }
}

</script>


<style>
    .status-approved { background-color: #e6f9ed; }
    .status-rejected { background-color: #fdeaea; }
    .status-blacklisted { background-color: #f2f2f2; }
    .status-pending { background-color: #ffffff; }


    .nav-link.router-link-active {
        font-weight: 600;
        border-bottom: 3px solid #0d6efd;
    }
</style>