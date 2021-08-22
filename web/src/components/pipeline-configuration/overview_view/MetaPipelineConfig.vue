<template>
    <div>
        <v-card @click="fold()"
            class="meta-pipeline-configuration"
            :style="{ height: folded? '200px' : '50px'}">   
            <v-icon class="fold-symbol">
                mdi-arrow-down
            </v-icon>   
            <div class="fold-symbol-bottom">
                <v-icon>
                    mdi-arrow-up
                </v-icon>    
            </div>      
        </v-card>
    </div>
</template>


<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";

@Component({
    name: "meta-pipeline-config",
})
export default class MetaPipelineConfig extends Vue {

    @Prop()
    private num2! : number

    @Prop()
    private offset_!: number

    private folded = false

    mounted(): void {
        this.$emit("yo", 3)
    }
    
    fold(): void {
        this.folded = !this.folded;
        console.log(this.num2);
    }

}
</script>

<style>
.meta-pipeline-configuration{
    min-width: none;
    display: inline-block;
}

.fold-symbol {
    margin: auto;
    left: 50%;
}
.meta-pipeline-configuration .fold-symbol-bottom {
    position: absolute;
    left: 50%;
    bottom: 0;
}
</style>