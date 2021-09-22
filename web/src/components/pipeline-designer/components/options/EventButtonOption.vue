<template>
    <v-btn @click="button_clicked()"  
        style="width: 100%" 
        small
       
    >
        {{
            option.title
        }}
    </v-btn>
</template>

<script lang="ts">
import { Component, Prop, Vue } from 'vue-property-decorator';

/**
 * Custom v-btn which calls a function on click with a
 * provided string
 */
@Component({})
export default class EventButtonOption extends Vue {

    /**
     * Node which uses this option, must have an 
     * onButtonClicked function which is called when the
     * button is clicked
     */
    @Prop()
    node!: { onButtonClicked: (input: string) => void };

    /**
     * Options for the button, includes the text of the button
     * and the case which is provided to the onButtonClicked function
     */
    @Prop()
    option!: {
        title: string,
        case: string
    }

    /**
     * Called when the button is clicked, calls 
     * onButtonClicked on the node
     */
    button_clicked(): void {
        this.node.onButtonClicked(this.option.case);
    }
}
</script>