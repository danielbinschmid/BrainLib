<template>
    <v-container>
       <div  v-for="(id, index) in ids" :key="id"
       class="param">
           <div class="param-inner">
               <config-param :id="id" :type="types[index]"/>
           </div>
           
       </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import ConfigParam from "./ConfigParam.vue";

@Component({
    name: "config-param-visualizer",
    components:  {ConfigParam},
})


export default class ConfigParamVisualizer extends Vue {
    @Prop()
    private ids!: string[];

    @Prop()
    private types!: string[];

    @Prop()
    private offset!: number;

    @Prop()
    private container_width!: number;

    mounted(): void {
        console.log(this.container_width);
    }
}
</script>

<style>
.param {
    position: relative;
    display: inline-block;
    width: 30%;
}

.param-inner{
    margin-right: auto;
    margin-left: auto;
}
</style>
