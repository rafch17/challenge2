<template>
  <v-app>
    <v-main>
      <v-container class="mt-10">
        <!-- Formulario -->
        <v-card class="pa-6 mx-auto" max-width="600" elevation="5">
          <h2 class="text-center mb-4">CRUD Vue + Flask + Redis</h2>

          <v-row align="center" justify="center">
            <v-col cols="8">
              <v-text-field
                v-model="title"
                label="Nueva tarea"
                placeholder="Escribe la tarea aquí"
                outlined
                dense
                clearable
              />
            </v-col>
            <v-col cols="4">
              <v-btn color="primary" large block @click="saveTask">
                {{ editingId ? "Actualizar" : "Crear" }}
              </v-btn>
            </v-col>
          </v-row>
        </v-card>

        <!-- Lista de tareas -->
        <v-card class="mt-6 mx-auto" max-width="600" elevation="3">
          <v-list>
            <v-list-item v-for="task in tasks" :key="task.id">
              <v-list-item-content>
                <v-list-item-title :class="{ done: task.done }">
                  {{ task.title }}
                </v-list-item-title>
              </v-list-item-content>

              <v-list-item-action>
                <v-btn icon color="orange" @click="editTask(task)">
                  <v-icon>mdi-pencil</v-icon>
                </v-btn>
                <v-btn icon color="red" @click="deleteTask(task.id)">
                  <v-icon>mdi-delete</v-icon>
                </v-btn>
              </v-list-item-action>
            </v-list-item>

            <v-list-item v-if="tasks.length === 0">
              <v-list-item-content class="text-center grey--text">
                No hay tareas, agrega una arriba
              </v-list-item-content>
            </v-list-item>
          </v-list>
        </v-card>
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
import axios from "axios"

export default {
  data() {
    return {
      tasks: [],
      title: "",
      editingId: null,
      API: "https://challenge2-backend.blueriver-68a872dc.eastus.azurecontainerapps.io/tasks"
    }
  },
  methods: {
    async loadTasks() {
      try {
        const res = await axios.get(this.API)
        this.tasks = res.data
      } catch (err) {
        console.error(err)
      }
    },
    async saveTask() {
      if (!this.title) return alert("Escribe una tarea")
      try {
        if (this.editingId) {
          await axios.put(`${this.API}/${this.editingId}`, {
            title: this.title,
            done: false
          })
          this.editingId = null
        } else {
          await axios.post(this.API, { title: this.title })
        }
        this.title = ""
        this.loadTasks()
      } catch (err) {
        console.error(err)
      }
    },
    editTask(task) {
      this.editingId = task.id
      this.title = task.title
    },
    async deleteTask(id) {
      if (!confirm("¿Eliminar tarea?")) return
      await axios.delete(`${this.API}/${id}`)
      this.loadTasks()
    }
  },
  mounted() {
    this.loadTasks()
  }
}
</script>

<style>
.done {
  text-decoration: line-through;
  color: grey;
  opacity: 0.7;
}
</style>
