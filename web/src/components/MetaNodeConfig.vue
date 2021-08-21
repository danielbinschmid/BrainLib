<template>
    <div>
        <v-card @click="fold()"
            class="meta-node-configuration"
            :style="{ height: folded? '200px' : '50px', width: width_ + 'px'}">   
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
    name: "meta-node-config",
})
export default class MetaNodeConfig extends Vue {
    private x_offsets!: number[];

    @Prop()
    private width_!: number;


    @Prop()
    private num2! : number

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

<style scoped>
.meta-node-configuration{
    display: inline-block;
}

.fold-symbol {
    margin: auto;
    margin-left: auto;
    margin-right: auto;
}
.meta-node-configuration .fold-symbol-bottom {
    position: absolute;
    left: 50%;
    bottom: 0;
}
</style>