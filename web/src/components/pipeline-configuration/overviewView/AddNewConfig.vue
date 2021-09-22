<template>
    <div>
            <v-hover>
                <v-btn class="fold-symbol2" @click="add()" :style="{width: canvasWidth + 'px', height: '40px'}">
                    <v-row>
                        <v-col v-for="i in noArrows" :key="i">
                            <v-icon>
                                mdi-table-row-plus-after
                            </v-icon>  
                        </v-col>
                    </v-row>
                    
                </v-btn>
            </v-hover>
        
    </div>
</template>



<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";
import CanvasPipelineOverview from "./CanvasPipelineOverview.vue";
@Component({
    name: "add-new-config",
})
export default class AddNewConfig extends Vue {
    private noArrows = 4;

    @Prop()
    private canvasWidth!: number;
add(): void {
    this.$emit("add");
}
}
</script>

<style scoped>
</style>